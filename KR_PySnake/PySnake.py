import pygame
import time
import random

pygame.init()

# Colours
white = (255, 255, 255)  # Footballs and alternating snake segments
red = (255, 0, 0)        # Team red for the snake
green = (34, 139, 34)    # Football pitch background
black = (0, 0, 0)        # Not really used, but kept for reference
yellow = (255, 255, 0)   # bonus football

# Screen settings
score_bar_height = 50    # space for goals and level
width, height = 600, 400  # pitch area
dis = pygame.display.set_mode((width, height + score_bar_height))  # total window with score bar
pygame.display.set_caption("Khad Football Snake Game")  # Window title

clock = pygame.time.Clock()
snake_block = 10   # Size of each snake segment
snake_speed = 15   # How fast the game runs (increase for harder game)

# Fonts
font_style = pygame.font.SysFont("bahnschrift", 25)
score_font = pygame.font.SysFont("comicsansms", 25)

# load football pitch image
pitch_img = pygame.image.load("KR_PySnake\\footballpitch.jpg")
pitch_img = pygame.transform.scale(pitch_img, (width, height))  # fit to pitch area

# Function to display the score as Goals
def display_goals(goals, level):
    # Render the score text and place it at top-left in the score bar
    pygame.draw.rect(dis, black, [0, 0, width, score_bar_height])  # clear score bar
    value = score_font.render("Goals: " + str(goals) + "  Level: " + str(level), True, white)
    dis.blit(value, [10, 10])

# Function to draw the snake
def draw_snake(snake_block, snake_list, y_offset):
    # Loop through each segment
    for i, x in enumerate(snake_list):
        # arsenal colours
        colour = red if i % 2 == 0 else white
        pygame.draw.rect(dis, colour, [x[0], x[1] + y_offset, snake_block, snake_block])

# Function to display messages like Game Over or instructions
def message(msg, colour, y_offset=0):
    mesg = font_style.render(msg, True, colour)
    # Display message middle screem, allow vertical offset
    dis.blit(mesg, [width / 6, (height + score_bar_height) / 3 + y_offset])

# Main game loop
def gameLoop():
    global snake_speed  # allow modifying the top-level snake_speed variable
    game_over = False
    game_close = False

    # middle screen start
    x1, y1 = width / 2, height / 2
    x1_change, y1_change = 0, 0

    snake_list = []
    length_of_snake = 1  # Initial snake length

    # Random starting position for the football (food)
    foodx = round(random.randrange(0, width - snake_block) / 10.0) * 10.0
    foody = round(random.randrange(0, height - snake_block) / 10.0) * 10.0

    # bonus football
    bonus_food = None  # (x, y) or None

    level = 1  # start level

    y_offset = score_bar_height  # offset 

    while not game_over:

        # Game over / restart screen
        while game_close:
            dis.blit(pitch_img, (0, y_offset))  # draw football pitch background below score bar
            message("You missed the goal!", red, 0)      # first line
            message("C - Play Again", red, 40)           # second line
            message("Q - Quit", red, 80)                 # third line 
            display_goals(length_of_snake - 1, level)
            pygame.display.update()

            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_q:  # Quit game completely
                        game_over = True
                        game_close = False
                    if event.key == pygame.K_c:  # Restart game loop
                        gameLoop()

        # movement events (arrow keys)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:  # Exit if window closed
                game_over = True
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    x1_change, y1_change = -snake_block, 0
                elif event.key == pygame.K_RIGHT:
                    x1_change, y1_change = snake_block, 0
                elif event.key == pygame.K_UP:
                    x1_change, y1_change = 0, -snake_block
                elif event.key == pygame.K_DOWN:
                    x1_change, y1_change = 0, snake_block

        # Wall collision: end game if snake hits edge of pitch
        if x1 >= width or x1 < 0 or y1 >= height or y1 < 0:
            game_close = True

        # Update snake head position
        x1 += x1_change
        y1 += y1_change
        dis.blit(pitch_img, (0, y_offset))  # football pitch background below score bar

        # Draw football as food
        pygame.draw.circle(dis, white, [int(foodx + snake_block/2), int(foody + snake_block/2) + y_offset], snake_block//2)

        # Draw bonus football if exists
        if bonus_food:
            pygame.draw.circle(dis, yellow, [int(bonus_food[0] + snake_block/2), int(bonus_food[1] + snake_block/2) + y_offset], snake_block//2)

        # Add new head to the snake list
        snake_head = [x1, y1]
        snake_list.append(snake_head)
        if len(snake_list) > length_of_snake:  # Keep snake at correct length
            del snake_list[0]

        # Check self collision
        for x in snake_list[:-1]:
            if x == snake_head:
                game_close = True  # End game if snake touches itself

        draw_snake(snake_block, snake_list, y_offset)  # Draw updated snake below score bar
        display_goals(length_of_snake - 1, level)       # Update goals display
        pygame.display.update()                         # Refresh screen

        # Check if snake ate the football
        scored = False
        if x1 == foodx and y1 == foody:
            # New random football position (snake logic)
            foodx = round(random.randrange(0, width - snake_block) / 10.0) * 10.0
            foody = round(random.randrange(0, height - snake_block) / 10.0) * 10.0
            length_of_snake += 1  # Grow snake as if scoring a goal
            scored = True

        # Check bonus football
        if bonus_food and x1 == bonus_food[0] and y1 == bonus_food[1]:
            length_of_snake += 2  # bonus growth
            bonus_food = None
            scored = True

        # occasionally spawn bonus football
        if not bonus_food and random.randint(1, 50) == 25:  # random chance
            bonus_food = (
                round(random.randrange(0, width - snake_block) / 10.0) * 10.0,
                round(random.randrange(0, height - snake_block) / 10.0) * 10.0
            )

        # level up every 5 goals
        if (length_of_snake - 1) // 5 + 1 > level:
            level += 1
            snake_speed += 2  # increase speed

        # goal flash
        if scored:
            message("GOAL!", white)
            pygame.display.update()
            pygame.time.delay(300)  # flash for 0.3 sec

        clock.tick(snake_speed)  # game speed

    pygame.quit()
    quit()

# Start the game
gameLoop()