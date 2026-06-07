import pygame
import sys
from backend.wordle import Wordle

#colors 
BLACK  = (18, 18, 19)
WHITE  = (255, 255, 255)
GRAY   = (120, 124, 126)
YELLOW = (201, 180, 88)
GREEN  = (106, 170, 100)
DARK   = (58, 58, 60)


TILE_SIZE = 60
MARGIN = 8

def draw_grid(screen, start_y):
    grid_rows = 6
    grid_cols = 5

    tile_pos = []
    
    # calculate total grid width then center it
    grid_width = grid_cols * (TILE_SIZE + MARGIN) - MARGIN
    start_x = (screen.get_width() - grid_width) // 2



    for row in range(grid_rows):
        for col in range(grid_cols):
            x = start_x + col * (TILE_SIZE + MARGIN)
            y = start_y + row * (TILE_SIZE + MARGIN)
            tile_pos.append( (x,y) ) #save pos
            pygame.draw.rect(screen, WHITE, (x, y, TILE_SIZE, TILE_SIZE))
    return tile_pos



def type_in_box(screen, font, current_guess, start_y):
    
    grid_width = 5 * (TILE_SIZE + MARGIN) - MARGIN
    start_x = (screen.get_width() - grid_width) // 2

    row = 0  # current guess row, you'll track this as a variable

    for col, letter in enumerate(current_guess):
        x = start_x + col * (TILE_SIZE + MARGIN)
        y = start_y + row * (TILE_SIZE + MARGIN)
        
        center_x = x + TILE_SIZE // 2
        center_y = y + TILE_SIZE // 2
        
        text = font.render(letter.upper(), True, GRAY)
        text_rect = text.get_rect(center=(center_x, center_y))
        screen.blit(text, text_rect)


def main():
    pygame.init()
    screen = pygame.display.set_mode((900, 700))
    pygame.display.set_caption("1v1 Wordle")
    font = pygame.font.SysFont("Arial", 48, bold=True)


    

    screen_width = screen.get_width()

    current_guess = ""

    with open("wordle_words.txt", "r") as file:
        word_list = file.read().splitlines()

    game = Wordle(word_list)

    running = True
    while running:
      
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                pygame.quit()
                sys.exit()

            if event.type == 768: # raw value for pygame.KEYDOWN
                if event.unicode.isalpha() and len(current_guess) < 5:
                    current_guess += event.unicode  # ← builds the string
                elif event.key == pygame.K_BACKSPACE:
                    current_guess = current_guess[:-1]  # ← backspace
                elif event.key == pygame.K_RETURN and len(current_guess) == 5:
                    if game.is_valid_word(current_guess):
                        print("submit:", current_guess)
                        #light up green shake or sum
                    else:
                        pass
                        #invaild input not in list shake and dont allow the submission


        screen.fill(BLACK)

        title = font.render("Wordle 1v1", True, (255, 255, 255))
        title_rect = title.get_rect(center=(screen_width // 2, 50))
        screen.blit(title, title_rect)

        tile_pos = draw_grid(screen, 100)  # 100 pushes it below the title
        type_in_box(screen, font, current_guess, 100)  # ← draws letters

        pygame.display.flip()

if __name__ == "__main__":
    main()



