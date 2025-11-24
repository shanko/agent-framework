import pygame
from pygame.locals import *

def main():
    # initialization code
    pygame.init()
    display = pygame.display.set_mode((640, 480))
    clock = pygame.time.Clock()
    
    # Paddle code
    paddle_width = 10
    paddle_height = 100
    paddle_x = 300
    paddle_y = 375
    paddle_speed_x = 0
    paddle_speed_y = 5
    
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT: 
                pygame.quit()
                sys.exit(0)
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    paddle_speed_x = -5
                elif event.key == pygame.K_RIGHT:
                    paddle_speed_x = 5
                elif event.key == pygame.K_UP:
                    paddle_speed_y = -5
                elif event.key == pygame.K_DOWN:
                    paddle_speed_y = 5
            elif event.type == pygame.KEYUP:
                if event.key == pygame.K_LEFT or event.key == pygame.K_RIGHT:
                    paddle_speed_x = 0
                elif event.key == pygame.K_UP or event.key == pygame.K_DOWN:
                    paddle_speed_y = 0
        
        # Update Paddle position
        paddle_x += paddle_speed_x
        paddle_y += paddle_speed_y
        # Collision detection code
        if (paddle_x < 10):
            paddle_x = 10
            paddle_speed_x *= -1
        elif (paddle_x > 630): 
            paddle_x = 630
            paddle_speed_x *= -1
        if (paddle_y < 10):
            paddle_y = 10
            paddle_speed_y *= -1
        elif (paddle_y > 370) :
            paddle_y = 370
            paddle_speed_y *= -1
        
        # draw everything here 
        display.fill((0,0,0))
        pygame.draw.rect(display, (255, 255, 255), (paddle_x,paddle_y,10,100))
        pygame.display.flip()
        clock.tick(60)

if __name__ == '__main__':
    main()