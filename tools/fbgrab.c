// fbgrab OUT.ppm : save what the active plane is scanning out (32 bit linear buffers only)
#include <fcntl.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>
#include <xf86drm.h>
#include <xf86drmMode.h>
int main(int argc, char **argv) {
    int fd = open(argc > 2 ? argv[2] : "/dev/dri/card1", O_RDWR | O_CLOEXEC);
    drmSetClientCap(fd, DRM_CLIENT_CAP_UNIVERSAL_PLANES, 1);
    drmModePlaneRes *planes = drmModeGetPlaneResources(fd);
    for (uint32_t i = 0; planes && i < planes->count_planes; i++) {
        drmModePlane *plane = drmModeGetPlane(fd, planes->planes[i]);
        if (!plane || !plane->fb_id) continue;
        drmModeFB2 *fb = drmModeGetFB2(fd, plane->fb_id);
        if (!fb || fb->width < 200) continue;
        printf("plane %u fb %u %ux%u format %.4s modifier %llx\n", plane->plane_id, fb->fb_id, fb->width, fb->height,
               (char *)&fb->pixel_format, (unsigned long long)fb->modifier);
        int prime;
        if (drmPrimeHandleToFD(fd, fb->handles[0], O_RDONLY | O_CLOEXEC, &prime)) { perror("prime"); return 1; }
        size_t size = (size_t)fb->pitches[0] * fb->height;
        uint8_t *pixels = mmap(0, size, PROT_READ, MAP_SHARED, prime, fb->offsets[0]);
        if (pixels == MAP_FAILED) { perror("mmap"); return 1; }
        FILE *out = fopen(argv[1], "wb");
        fprintf(out, "P6\n%u %u\n255\n", fb->width, fb->height);
        uint8_t *line = malloc(fb->width * 3);
        uint64_t sum[4] = {0};
        for (uint32_t y = 0; y < fb->height; y++) {
            uint8_t *row = pixels + (size_t)y * fb->pitches[0];
            for (uint32_t x = 0; x < fb->width; x++) {
                for (int c = 0; c < 3; c++) line[x * 3 + c] = row[x * 4 + 2 - c];
                for (int c = 0; c < 4; c++) sum[c] += row[x * 4 + c];
            }
            fwrite(line, 3, fb->width, out);
        }
        fclose(out);
        double n = (double)fb->width * fb->height;
        printf("mean B %.1f G %.1f R %.1f A %.1f\n", sum[0] / n, sum[1] / n, sum[2] / n, sum[3] / n);
        return 0;
    }
    fprintf(stderr, "no active framebuffer\n");
    return 1;
}
