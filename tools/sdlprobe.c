// sdlprobe SECONDS : draw a green screen with a moving red box through SDL_Renderer
#include <SDL.h>
#include <stdio.h>
#include <stdlib.h>
int main(int argc, char **argv) {
    if (SDL_Init(SDL_INIT_VIDEO | SDL_INIT_GAMECONTROLLER)) { printf("init: %s\n", SDL_GetError()); return 1; }
    SDL_Window *w = SDL_CreateWindow("probe", 0, 0, 1280, 720, SDL_WINDOW_FULLSCREEN_DESKTOP);
    SDL_Renderer *r = SDL_CreateRenderer(w, -1, SDL_RENDERER_ACCELERATED | SDL_RENDERER_PRESENTVSYNC);
    if (!r) { printf("renderer: %s\n", SDL_GetError()); return 1; }
    SDL_RendererInfo info; SDL_GetRendererInfo(r, &info);
    int width, height; SDL_GetRendererOutputSize(r, &width, &height);
    Uint32 start = SDL_GetTicks(), frames = 0, seconds = atoi(argv[1]);
    while (SDL_GetTicks() - start < seconds * 1000) {
        SDL_Event e; while (SDL_PollEvent(&e)) {}
        SDL_SetRenderDrawColor(r, 0, 160, 0, 255); SDL_RenderClear(r);
        SDL_Rect box = {(int)(frames * 8 % (width - 300)), height / 3, 300, 300};
        SDL_SetRenderDrawColor(r, 220, 0, 0, 255); SDL_RenderFillRect(r, &box);
        SDL_RenderPresent(r); frames++;
    }
    printf("driver %s renderer %s %dx%d, %.1f fps, last error '%s'\n", SDL_GetCurrentVideoDriver(), info.name, width, height, frames / (float)seconds, SDL_GetError());
    SDL_Quit(); return 0;
}
