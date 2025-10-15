import pygame

from .engine import Simulation

WIDTH, HEIGHT = 1000, 700
FPS = 60
BG_COLOR = (25, 25, 28)


def run() -> None:
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Traffic Management System — OS Scheduling Simulation")
    clock = pygame.time.Clock()

    sim = Simulation(screen)

    running = True
    while running:
        dt_ms = clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                sim.handle_key(event.key)

        screen.fill(BG_COLOR)
        sim.step(dt_ms)
        sim.draw()
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    run()


