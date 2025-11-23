import json
from typing import List, Optional, Any
from vanaras.llm.llm_client import ask_llm
from vanaras.core.task import Task

class Agent:
    def __init__(
        self,
        role: str,
        goal: str,
        backstory: str,
        tools: List[Any] = None,
        memory: bool = False,
        human_input: bool = False,
        verbose: bool = False
    ):
        self.role = role
        self.goal = goal
        self.backstory = backstory
        self.tools = tools or []
        self.human_input = human_input
        self.verbose = verbose
        self.memory = None

        if memory:
            from vanaras.core.memory_agent import MemoryAgent
            self.memory = []
        
        # Plugin system integration
        self._setup_plugins()
        
        self.system_prompt = self._build_system_prompt()
    
    def _setup_plugins(self):
        """Setup enterprise plugins if available."""
        try:
            from vanaras.core.plugins import features, plugin_manager
            
            # Check for audit logging
            if features.is_enabled('audit_logging'):
                audit_logger_class = plugin_manager.get_audit_logger()
                if audit_logger_class:
                    self.audit_logger = audit_logger_class()
                    self._log_audit('agent.created', 'system', metadata={
                        'role': self.role,
                        'goal': self.goal
                    })
                else:
                    self.audit_logger = None
            else:
                self.audit_logger = None
        except ImportError:
            # Plugin system not available
            self.audit_logger = None
    
    def _log_audit(self, event_type: str, user_id: str, **kwargs):
        """Log an audit event if audit logging is enabled."""
        if self.audit_logger:
            self.audit_logger.log_event(event_type, user_id, **kwargs)


    def _build_system_prompt(self) -> str:
        """Build the system prompt for the agent."""
        prompt = f"You are {self.role}.\n"
        prompt += f"Your goal: {self.goal}\n"
        prompt += f"Background: {self.backstory}\n\n"
        
        if self.tools:
            prompt += "Available Tools:\n"
            for tool in self.tools:
                if hasattr(tool, 'name') and hasattr(tool, 'description'):
                    prompt += f"- {tool.name}: {tool.description}\n"
        
        prompt += "\nYou must think step-by-step and provide your final answer.\n"
        return prompt

    def execute(self, task, expected_output: str = "", max_iterations: int = 10, metrics_collector=None) -> str:
        """
        Execute method - routes to execute_task for compatibility.
        Can accept either a Task object or a string description.
        """
        from vanaras.core.task import Task
        
        # If task is a string, create a Task object
        if isinstance(task, str):
            task_obj = Task(description=task, expected_output=expected_output, agent=self)
            return self.execute_task(task_obj, context="", metrics_collector=metrics_collector)
        # If task is already a Task object
        elif isinstance(task, Task):
            return self.execute_task(task, context="", metrics_collector=metrics_collector)
        else:
            return f"Error: Invalid task type: {type(task)}"

    def execute_task(self, task: Task, context: str = None, metrics_collector=None) -> str:
        """
        Executes a task by constructing a persona-based prompt.
        """
        # Extract task description
        task_description = task.description
        expected_output = task.expected_output
        
        # Construct System Prompt with Persona and CoT Instructions
        system_message = (
            f"You are {self.role}.\n"
            f"Goal: {self.goal}\n"
            f"Backstory: {self.backstory}\n"
            f"Your task is to produce the expected output based on the description.\n"
        )
        
        if self.tools:
            system_message += "\nYOU HAVE ACCESS TO THE FOLLOWING TOOLS:\n"
            for tool in self.tools:
                # Check if it's a LangChain adapter
                if hasattr(tool, "to_vanaras_tool"):
                    t_info = tool.to_vanaras_tool()
                # Check if it's a generic object with name/description (like FileTool)
                elif hasattr(tool, "name") and hasattr(tool, "description"):
                    t_info = {
                        "name": tool.name, 
                        "description": tool.description,
                        "args_schema": getattr(tool, "args_schema", {})
                    }
                # Fallback for dicts
                elif isinstance(tool, dict):
                    t_info = tool
                else:
                    t_info = {"name": str(tool), "description": "Unknown tool"}
                
                system_message += f"- {t_info['name']}: {t_info['description']}\n"
                system_message += f"  Args: {t_info.get('args_schema', {})}\n"
            
            system_message += (
                "\nTo use a tool, you MUST format your response as:\n"
                "Action: [Tool Name]\n"
                "Action Input: [JSON arguments]\n"
                "\n⚠️ CRITICAL RULES FOR write_file TOOL:\n"
                "1. You MUST use the exact arguments defined: 'path' and 'content'\n"
                "2. Do NOT invent arguments like 'query'\n"
                "3. The 'content' argument MUST contain the COMPLETE, FULL file content\n"
                "4. NEVER use phrases like 'the code above', 'the complete code', 'see above', or any other placeholder\n"
                "5. If you cannot provide the full code in one call, break it into multiple steps or provide an error\n"
                "\nEXAMPLE write_file usage:\n"
                "Action: write_file\n"
                "Action Input: {\"path\": \"sandbox/example.py\", \"content\": \"import os\\n\\ndef main():\\n    print('Hello')\\n\\nif __name__ == '__main__':\\n    main()\"}\n"
                "\n⚠️ DO NOT EXPLAIN what you're doing in Action Input - ONLY provide the JSON!\n"
            )

        system_message += (
            "\nYOU MUST FORMAT YOUR RESPONSE AS FOLLOWS:\n"
            "Thought: [Your reasoning process and analysis]\n"
            "Final Answer: [Your final output]\n"
        )
        
        # Build user content
        user_content = f"Task Description: {task_description}\n"
        user_content += f"Expected Output: {expected_output}\n"
        # The original `context` parameter is removed, so we don't add it here.

        messages = [
            {"role": "system", "content": system_message},
            {"role": "user", "content": user_content}
        ]

        if self.verbose:
            print(f"[{self.role}] Working on task: {task_description[:50]}...")

        from vanaras.core.logger import logger
        logger.log("AGENT_START", {
            "role": self.role,
            "goal": self.goal,
            "task": task_description
        })

        # ReAct Loop
        iterations = 0
        max_iterations = 10  # Default max iterations
        
        while iterations < max_iterations:
            iterations += 1
            
            # Use streaming if verbose to show progress in real-time
            if self.verbose:
                print(f"[{self.role}] Step {iterations}/{max_iterations}: Thinking...", end="", flush=True)
                
                # Log thought start
                from vanaras.core.logger import logger
                logger.log("AGENT_THOUGHT", {"role": self.role, "step": iterations, "thought": "Thinking..."})
                
                response_stream = ask_llm(messages, stream=True)
                
                if isinstance(response_stream, dict) and "error" in response_stream:
                     err = f"Error: {response_stream['error']}"
                     logger.log("AGENT_ERROR", {"error": err})
                     return err
                
                content = ""
                # Clear "Thinking..." line completely
                print("\r" + " " * 30 + "\r", end="", flush=True)
                
                for line in response_stream:
                    if line:
                        try:
                            chunk = json.loads(line)
                            if "message" in chunk and "content" in chunk["message"]:
                                token = chunk["message"]["content"]
                                print(token, end="", flush=True)
                                content += token
                            if "done" in chunk and chunk["done"]:
                                break
                        except:
                            pass
                print() # Newline after stream
                
            else:
                response = ask_llm(messages, metrics_collector=metrics_collector)
                
                if "error" in response:
                    err = f"Error: {response['error']}"
                    logger.log("AGENT_ERROR", {"error": err})
                    return err
                    
                content = response.get("message", {}).get("content", "")
            
            # Log Thought (for structured logging)
            if "Thought:" in content:
                thought = content.split("Thought:")[1].split("Action:")[0].split("Final Answer:")[0].strip()
                logger.log("AGENT_THOUGHT", {
                    "role": self.role,
                    "thought": thought
                })
                if self.verbose:
                    print(f"[{self.role}] Thought: {thought[:50]}...")

            # Check for Tool Action FIRST
            if "Action:" in content and "Action Input:" in content:
                try:
                    action = content.split("Action:")[1].split("\n")[0].strip()
                    # Remove brackets if present (e.g., [ToolName] -> ToolName)
                    if action.startswith("[") and action.endswith("]"):
                        action = action[1:-1]
                        
                    action_input_str = content.split("Action Input:")[1].strip()
                    if "Observation:" in action_input_str:
                        action_input_str = action_input_str.split("Observation:")[0].strip()
                    
                    # Clean up markdown code blocks
                    if "```json" in action_input_str:
                        action_input_str = action_input_str.split("```json")[1].split("```")[0].strip()
                    elif "```" in action_input_str:
                        action_input_str = action_input_str.split("```")[1].split("```")[0].strip()

                    if not action_input_str:
                        raise ValueError("Action Input is empty.")

                    # Try to parse JSON
                    try:
                        # Use raw_decode to handle extra text after the JSON object
                        # e.g. {"path": "foo"} \n\n Some explanation...
                        decoder = json.JSONDecoder()
                        action_input, _ = decoder.raw_decode(action_input_str)
                    except json.JSONDecodeError as e:
                        # Fallback: Try ast.literal_eval for single-quoted dicts (Python style)
                        try:
                            import ast
                            action_input = ast.literal_eval(action_input_str)
                            if not isinstance(action_input, dict):
                                raise ValueError("Parsed input is not a dictionary")
                        except Exception:
                            # Only fallback to query if the tool supports it
                            tool_obj_check = next((t for t in self.tools if (hasattr(t, "tool") and t.tool.name == action) or (hasattr(t, "name") and t.name == action) or (isinstance(t, dict) and t["name"] == action)), None)
                            
                            supports_query = False
                            if tool_obj_check:
                                if hasattr(tool_obj_check, "args_schema") and "query" in tool_obj_check.args_schema:
                                    supports_query = True
                                elif isinstance(tool_obj_check, dict) and "query" in tool_obj_check.get("args_schema", {}):
                                    supports_query = True

                            if supports_query and "{" not in action_input_str:
                                 action_input = {"query": action_input_str}
                            else:
                                 # Last resort: Regex extraction for write_file (common failure point)
                                 if action == "write_file":
                                     import re
                                     
                                     # Multiple regex strategies to extract path and content
                                     # Strategy 1: Standard JSON-like with quotes
                                     path_match = re.search(r'["\']?path["\']?\s*[:\s=]\s*["\']([^"\']+)["\']', action_input_str, re.IGNORECASE)
                                     
                                     # Strategy 2: For content, capture everything after "content" key until end/closing brace
                                     # This handles multiline content better
                                     content_match = re.search(r'["\']?content["\']?\s*[:\s=]\s*["\']?([\s\S]+)', action_input_str, re.IGNORECASE)
                                     
                                     if path_match and content_match:
                                         # Extract and clean content
                                         content_val = content_match.group(1)
                                         
                                         # Remove trailing quotes, braces, or commas
                                         content_val = content_val.rstrip()
                                         while content_val and content_val[-1] in ['"', "'", "}", ","]:
                                             content_val = content_val[:-1].rstrip()
                                         
                                         # Remove leading quote if present
                                         if content_val and content_val[0] in ['"', "'"]:
                                             content_val = content_val[1:]
                                         
                                         action_input = {
                                             "path": path_match.group(1).strip(),
                                             "content": content_val
                                         }
                                         
                                         if self.verbose:
                                             print(f"[{self.role}] Recovered write_file args via regex: path={action_input['path']}, content_length={len(action_input['content'])}")
                                     else:
                                         print(f"DEBUG: Failed to parse JSON or Regex. Raw Input:\n{action_input_str[:500]}...\n[END RAW INPUT]")
                                         raise ValueError(f"Invalid JSON input and tool '{action}' does not support raw string input (query). Please provide JSON arguments.")
                                 else:
                                     raise ValueError(f"Invalid JSON input and tool '{action}' does not support raw string input (query). Please provide JSON arguments.") 

                    # Find tool
                    tool_obj = next((t for t in self.tools if (hasattr(t, "tool") and t.tool.name == action) or (hasattr(t, "name") and t.name == action) or (isinstance(t, dict) and t["name"] == action)), None)
                    
                    if tool_obj:
                        # HITL Check
                        if self.human_input:
                            print(f"\n✋ [HITL] Agent '{self.role}' wants to execute tool '{action}'")
                            print(f"   Args: {action_input}")
                            user_choice = input("   Proceed? (y/n/feedback): ").strip().lower()
                            
                            if user_choice == 'n':
                                print("   ❌ Execution denied.")
                                messages.append({"role": "assistant", "content": content})
                                messages.append({"role": "user", "content": "User denied tool execution. Stop and provide a Final Answer explaining why."})
                                continue
                                
                            elif user_choice != 'y':
                                 print(f"   🗣️ Feedback: {user_choice}")
                                 messages.append({"role": "assistant", "content": content})
                                 messages.append({"role": "user", "content": f"User feedback: {user_choice}. Adjust your tool call."})
                                 continue

                        if self.verbose:
                            print(f"[{self.role}] Invoking Tool: {action} with {action_input}")
                        
                        # Execute
                        if hasattr(tool_obj, "execute"):
                            tool_result = tool_obj.execute(**action_input)
                        else:
                            tool_result = "Tool execution not supported for this type."
                            
                        # Feed back to LLM
                        messages.append({"role": "assistant", "content": content})
                        messages.append({"role": "user", "content": f"Tool Output: {tool_result}\nNow provide the Final Answer or another Action."})
                        continue
                        
                except TypeError as e:
                    if "unexpected keyword argument" in str(e):
                         valid_args = getattr(tool_obj, "args_schema", "unknown")
                         err_msg = f"Tool execution failed: Invalid arguments. Expected arguments: {valid_args}. Error: {e}"
                    else:
                         err_msg = f"Tool execution failed: {e}"
                    print(err_msg)
                    messages.append({"role": "assistant", "content": content})
                    messages.append({"role": "user", "content": err_msg})
                    continue
                except Exception as e:
                    print(f"Tool execution failed: {e}")
                    messages.append({"role": "assistant", "content": content})
                    messages.append({"role": "user", "content": f"Tool execution error: {e}"})
                    continue

            # Check for Final Answer
            if "Final Answer:" in content:
                final_answer = content.split("Final Answer:")[1].strip()
                logger.log("AGENT_END", {
                    "role": self.role,
                    "content": final_answer[:100] + "..." if len(final_answer) > 100 else final_answer
                })
                if self.verbose:
                    print(f"[{self.role}] Finished task.")
                return final_answer

            # If no action and no final answer, but we have content, maybe treat as answer?
            # Or prompt to finish.
            if iterations == max_iterations:
                return content

        return "Max iterations reached without Final Answer."

    def to_dict(self):
        return {
            "role": self.role,
            "goal": self.goal,
            "backstory": self.backstory
        }
