// file_lab.c
// Build target: x86_64 Linux, glibc >= 2.35
// Menu IO uses only read/write. libc stdio functions are only called in trigger menu.

#define _GNU_SOURCE
#include <unistd.h>
#include <stdint.h>
#include <stddef.h>
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <dlfcn.h>
#include <errno.h>

#define INBUF_SZ 0x400
#define MAX_RW   0x100000

typedef unsigned long long u64;

static void wstr(const char *s) {
    size_t n = 0;
    while (s[n]) n++;
    (void)write(1, s, n);
}

static void wbytes(const void *p, size_t n) {
    const char *c = (const char *)p;
    while (n) {
        ssize_t r = write(1, c, n);
        if (r <= 0) _exit(1);
        c += r;
        n -= (size_t)r;
    }
}

static void wbytes_hex(const void *p, size_t n) {
    static const char *hex = "0123456789abcdef";
    const unsigned char *u = (const unsigned char *)p;
    char pair[2];

    for (size_t i = 0; i < n; i++) {
        pair[0] = hex[u[i] >> 4];
        pair[1] = hex[u[i] & 0xf];
        wbytes(pair, 2);
    }
}

static const char *skip_hex_ws(const char *s) {
    while (*s == ' ' || *s == '\t')
        s++;
    return s;
}

static int nibble_from(unsigned char c) {
    if (c >= '0' && c <= '9')
        return (int)(c - '0');
    if (c >= 'a' && c <= 'f')
        return (int)(c - 'a' + 10);
    if (c >= 'A' && c <= 'F')
        return (int)(c - 'A' + 10);
    return -1;
}

static void hex_decode_fixed(const char *s, unsigned char *out, size_t want) {
    s = skip_hex_ws(s);
    if (s[0] == '0' && (s[1] == 'x' || s[1] == 'X'))
        s += 2;
    s = skip_hex_ws(s);

    if (want == 0) {
        if (*s)
            _exit(1);
        return;
    }

    for (size_t i = 0; i < want; i++) {
        int hi = nibble_from((unsigned char)s[2 * i]);
        int lo = nibble_from((unsigned char)s[2 * i + 1]);
        if (hi < 0 || lo < 0)
            _exit(1);
        out[i] = (unsigned char)(((unsigned)hi << 4) | (unsigned)lo);
    }
    s += 2 * want;
    s = skip_hex_ws(s);
    if (*s)
        _exit(1);
}

static char *read_line_alloc(void) {
    size_t cap = 256;
    size_t len = 0;
    char *buf = malloc(cap);

    if (!buf)
        _exit(1);

    for (;;) {
        if (len + 1 >= cap) {
            size_t ncap = cap * 2;
            if (ncap < cap)
                _exit(1);
            char *nb = realloc(buf, ncap);
            if (!nb) {
                free(buf);
                _exit(1);
            }
            buf = nb;
            cap = ncap;
        }
        char ch;
        ssize_t r = read(0, &ch, 1);
        if (r <= 0) {
            free(buf);
            _exit(0);
        }
        if (ch == '\n') {
            buf[len] = 0;
            return buf;
        }
        buf[len++] = ch;
    }
}

static ssize_t read_line(char *buf, size_t cap) {
    if (cap == 0) return -1;

    size_t off = 0;
    while (off + 1 < cap) {
        char ch;
        ssize_t r = read(0, &ch, 1);
        if (r <= 0) return r;
        if (ch == '\n') break;
        buf[off++] = ch;
    }
    buf[off] = 0;
    return (ssize_t)off;
}

static u64 parse_u64(const char *s) {
    while (*s == ' ' || *s == '\t') s++;

    int base = 10;
    if (s[0] == '0' && (s[1] == 'x' || s[1] == 'X')) {
        base = 16;
        s += 2;
    }

    u64 v = 0;
    while (*s) {
        unsigned c = (unsigned char)*s;
        int d;

        if ('0' <= c && c <= '9') d = c - '0';
        else if ('a' <= c && c <= 'f') d = c - 'a' + 10;
        else if ('A' <= c && c <= 'F') d = c - 'A' + 10;
        else break;

        if (d >= base) break;
        v = v * (u64)base + (u64)d;
        s++;
    }
    return v;
}

static u64 ask_u64(const char *prompt) {
    char buf[INBUF_SZ];

    wstr(prompt);
    if (read_line(buf, sizeof(buf)) <= 0) _exit(0);
    return parse_u64(buf);
}

static void ask_string(const char *prompt, char *buf, size_t cap) {
    wstr(prompt);
    if (read_line(buf, cap) <= 0) _exit(0);
}

static void print_hex_u64(u64 v) {
    char out[2 + 16 + 1];
    static const char *hex = "0123456789abcdef";

    out[0] = '0';
    out[1] = 'x';
    for (int i = 0; i < 16; i++) {
        out[2 + i] = hex[(v >> ((15 - i) * 4)) & 0xf];
    }
    out[18] = 0;
    wstr(out);
}

static void show_info(void) {
    wstr("\n[process info]\n");
    wstr("  pid        : ");
    print_hex_u64((u64)getpid());
    wstr("\n");

    wstr("  main       : ");
    print_hex_u64((u64)(uintptr_t)&show_info);
    wstr("\n");

    void *p_puts = dlsym(RTLD_DEFAULT, "puts");
    void *p_printf = dlsym(RTLD_DEFAULT, "printf");
    void *p_gets = dlsym(RTLD_DEFAULT, "gets");
    void *p_scanf = dlsym(RTLD_DEFAULT, "scanf");
    void *p_stdout = dlsym(RTLD_DEFAULT, "stdout");
    void *p_stdin = dlsym(RTLD_DEFAULT, "stdin");
    void *p_stderr = dlsym(RTLD_DEFAULT, "stderr");

    wstr("  puts       : "); print_hex_u64((u64)(uintptr_t)p_puts); wstr("\n");
    wstr("  printf     : "); print_hex_u64((u64)(uintptr_t)p_printf); wstr("\n");
    wstr("  gets       : "); print_hex_u64((u64)(uintptr_t)p_gets); wstr("  # may be NULL on some builds\n");
    wstr("  scanf      : "); print_hex_u64((u64)(uintptr_t)p_scanf); wstr("\n");
    wstr("  &stdout sym: "); print_hex_u64((u64)(uintptr_t)p_stdout); wstr("\n");
    wstr("  &stdin sym : "); print_hex_u64((u64)(uintptr_t)p_stdin); wstr("\n");
    wstr("  &stderr sym: "); print_hex_u64((u64)(uintptr_t)p_stderr); wstr("\n");

    if (p_stdout) {
        void *real_stdout = *(void **)p_stdout;
        wstr("  stdout FILE: ");
        print_hex_u64((u64)(uintptr_t)real_stdout);
        wstr("\n");
    }
    if (p_stdin) {
        void *real_stdin = *(void **)p_stdin;
        wstr("  stdin FILE : ");
        print_hex_u64((u64)(uintptr_t)real_stdin);
        wstr("\n");
    }
    if (p_stderr) {
        void *real_stderr = *(void **)p_stderr;
        wstr("  stderr FILE: ");
        print_hex_u64((u64)(uintptr_t)real_stderr);
        wstr("\n");
    }
}

static void arb_read(void) {
    u64 addr = ask_u64("addr hex/dec > ");
    u64 len  = ask_u64("len  hex/dec > ");

    if (len > MAX_RW) {
        wstr("[-] len too large\n");
        return;
    }

    int hex_out = ask_u64("output as hex string? 1=yes 0=no (raw bytes) > ") != 0;

    wstr("[data begin]\n");
    if (hex_out)
        wbytes_hex((void *)(uintptr_t)addr, (size_t)len);
    else
        wbytes((void *)(uintptr_t)addr, (size_t)len);
    wstr("\n[data end]\n");
}

static void arb_write(void) {
    u64 addr = ask_u64("addr hex/dec > ");
    u64 len  = ask_u64("len  hex/dec > ");

    if (len > MAX_RW) {
        wstr("[-] len too large\n");
        return;
    }

    int hex_in = ask_u64("input as hex string? 1=yes 0=no (raw bytes) > ") != 0;

    unsigned char *p = (unsigned char *)(uintptr_t)addr;

    if (hex_in) {
        wstr("hex string > ");
        char *line = read_line_alloc();
        hex_decode_fixed(line, p, (size_t)len);
        free(line);
    } else {
        wstr("raw bytes > ");
        u64 left = len;
        while (left) {
            ssize_t r = read(0, p, (size_t)left);
            if (r <= 0)
                _exit(0);
            p += r;
            left -= (u64)r;
        }
    }

    wstr("\n[+] write done\n");
}

static void call_puts(void) {
    typedef int (*puts_t)(const char *);
    puts_t fn = (puts_t)dlsym(RTLD_DEFAULT, "puts");
    if (!fn) {
        wstr("[-] puts not found\n");
        return;
    }

    u64 s = ask_u64("puts(char *s), s > ");
    fn((const char *)(uintptr_t)s);
}

static void call_gets(void) {
    typedef char *(*gets_t)(char *);
    gets_t fn = (gets_t)dlsym(RTLD_DEFAULT, "gets");
    if (!fn) {
        wstr("[-] gets not found in this libc/build\n");
        return;
    }

    u64 buf = ask_u64("gets(char *buf), buf > ");
    wstr("[gets is now reading through libc stdio]\n");
    fn((char *)(uintptr_t)buf);
}

static void call_printf(void) {
    typedef int (*printf_t)(const char *, ...);
    printf_t fn = (printf_t)dlsym(RTLD_DEFAULT, "printf");
    if (!fn) {
        wstr("[-] printf not found\n");
        return;
    }

    u64 fmt = ask_u64("printf(char *fmt, ...), fmt > ");
    u64 a[6];

    for (int i = 0; i < 6; i++) {
        char prompt[32] = "arg0 hex/dec > ";
        prompt[3] = (char)('0' + i);
        a[i] = ask_u64(prompt);
    }

    fn((const char *)(uintptr_t)fmt,
       a[0], a[1], a[2], a[3], a[4], a[5]);
}

static void call_scanf(void) {
    typedef int (*scanf_t)(const char *, ...);
    scanf_t fn = (scanf_t)dlsym(RTLD_DEFAULT, "scanf");
    if (!fn) {
        wstr("[-] scanf not found\n");
        return;
    }

    u64 fmt = ask_u64("scanf(char *fmt, ...), fmt > ");
    u64 a[6];

    for (int i = 0; i < 6; i++) {
        char prompt[32] = "arg0 hex/dec > ";
        prompt[3] = (char)('0' + i);
        a[i] = ask_u64(prompt);
    }

    wstr("[scanf is now reading through libc stdio]\n");
    fn((const char *)(uintptr_t)fmt,
       (void *)(uintptr_t)a[0],
       (void *)(uintptr_t)a[1],
       (void *)(uintptr_t)a[2],
       (void *)(uintptr_t)a[3],
       (void *)(uintptr_t)a[4],
       (void *)(uintptr_t)a[5]);
}

static void trigger_menu(void) {
    for (;;) {
        wstr(
            "\n=== libc classic IO trigger ===\n"
            "1. puts(s)\n"
            "2. printf(fmt, a0..a5)\n"
            "3. gets(buf)\n"
            "4. scanf(fmt, p0..p5)\n"
            "5. back\n"
            "> "
        );

        char buf[INBUF_SZ];
        if (read_line(buf, sizeof(buf)) <= 0) _exit(0);
        u64 c = parse_u64(buf);

        switch (c) {
            case 1: call_puts(); break;
            case 2: call_printf(); break;
            case 3: call_gets(); break;
            case 4: call_scanf(); break;
            case 5: return;
            default: wstr("?\n"); break;
        }
    }
}

static void call_setvbuf(void) {
    wstr("setvbuf\n");
    u64 fp = ask_u64("fp > ");
    u64 buf = ask_u64("buf > ");
    u64 size = ask_u64("size > ");
    u64 type = ask_u64("type > \n 0: _IOFBF\n 1: _IOLBF\n 2: _IONBF\n ");
    (void)setvbuf((FILE *)(uintptr_t)fp, (char *)(uintptr_t)buf, (int)type, (size_t)size);
}

static void io_file_operate(void) {
    wstr("io file operate\n");
    wstr("1. setvbuf\n");
    switch (ask_u64("choice > ")) {
        case 1: call_setvbuf(); break;
        default: wstr("?\n"); break;
    }
}

static void main_menu(void) {
    for (;;) {
        wstr(
            "\n=== FILE lab: glibc >= 2.35 ===\n"
            "1. info / leak common addresses\n"
            "2. arbitrary read arbitrary bytes\n"
            "3. arbitrary write arbitrary bytes\n"
            "4. trigger libc classic IO functions\n"
            "5. io file operate\n"
            "6. exit\n"
            "> "
        );

        char buf[INBUF_SZ];
        if (read_line(buf, sizeof(buf)) <= 0) _exit(0);
        u64 c = parse_u64(buf);

        switch (c) {
            case 1: show_info(); break;
            case 2: arb_read(); break;
            case 3: arb_write(); break;
            case 4: trigger_menu(); break;
            case 5: io_file_operate(); break;
            case 6: exit(0);
            default: wstr("?\n"); break;
        }
    }
}

int main(void) {
    main_menu();
    return 0;
}