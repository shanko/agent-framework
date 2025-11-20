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
            self.memory = MemoryAgent()

    def execute_task(self, task: Task, context: str = None) -> str:
        """
        Executes a task by constructing a persona-based prompt.
        """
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
            )

        system_message += (
            "\nYOU MUST FORMAT YOUR RESPONSE AS FOLLOWS:\n"
            "Thought: [Your reasoning process and analysis]\n"
            "Final Answer: [Your final output]\n"
        )

        # User Message with Task and Context
        user_content = f"Task Description: {task.description}\n"
        user_content += f"Expected Output: {task.expected_output}\n"
        if context:
            user_content += f"Context from previous steps:\n{context}\n"

        messages = [
            {"role": "system", "content": system_message},
            {"role": "user", "content": user_content}
        ]

        if self.verbose:
            print(f"[{self.role}] Working on task: {task.description[:50]}...")

        from vanaras.core.logger import logger
        logger.log("AGENT_START", {
            "role": self.role,
            "goal": self.goal,
            "task": task.description
        })

        # ReAct Loop
        iterations = 0
        max_iterations = 10
        
        while iterations < max_iterations:
            iterations += 1
            response = ask_llm(messages)
            
            if "error" in response:
                err = f"Error: {response['error']}"
                logger.log("AGENT_ERROR", {"error": err})
                return err
                
            content = response.get("message", {}).get("content", "")
            
            # Log Thought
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
                        
                    action_input_str = content.split("Action Input:")[1].split("\n")[0].strip()
                    
                    # Try to parse JSON
                    try:
                        action_input = json.loads(action_input_str)
                    except:
                        action_input = {"query": action_input_str} 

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
