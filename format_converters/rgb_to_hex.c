#include <stdio.h>
#include <string.h>

#ifdef _WIN32
#include <windows.h>
#endif

static inline char _decimal_to_hex(int decimal) {
    const char ASCII_NUMBER_START = 48;
    const char ASCII_CAPITAL_LETTER_START = 65;

    return decimal < 10 ? ASCII_NUMBER_START + decimal : ASCII_CAPITAL_LETTER_START + decimal - 10;
}

static inline int _invalid_input(char *bad_input) {
    printf("Invaid input `%s` provided, all three values should be numbers ranging from 0-255", bad_input);
    return 1;
}

int main(int argc, char *argv[]) {
    if (argc < 2) {
#ifdef _WIN32
        printf("Convert three 0-255 RGB values to hex and copies it to the clipboard.\nUse like `rgb_to_hex.exe # # #`\n");
#else
        printf("Convert three 0-255 RGB values to hex.\nUse like `rgb_to_hex # # #`\n");
#endif
        return 0;
    }
    if (argc != 4) {
        printf("Please provide exactly three numbers.\n");
        return 0;
    }

    const size_t outputLength = 7;
    char hex[outputLength];

    // check all three entered strings, validate them, and read in as int
    for (unsigned i = 1; i < 4; ++i) {
        unsigned len = strlen(argv[i]);
        if (len > 3) {
            return _invalid_input(argv[i]);
        }

        int rgb_value = 0;
        for (unsigned j = 0; j < len; ++j) {
            char currentChar = argv[i][j];
            if (currentChar < '0' || currentChar > '9') {
                return _invalid_input(argv[i]);
            }
            // Take char * 10 since we read most signifigant number first
            // Example: 255 we read 2 -> 25 -> 255 after this loops twice
            // And - 48 to get correct int val from ascii char
            rgb_value = (rgb_value * 10) + (currentChar - 48);
        }
        if (rgb_value > 255) {
            return _invalid_input(argv[i]);
        }

        const int left = rgb_value / 16;
        const int right = rgb_value % 16;

        const int hex_index = (i * 2) - 1;

        hex[hex_index] = _decimal_to_hex(left);
        hex[hex_index + 1] = _decimal_to_hex(right);
    }

    hex[0] = '#';

    printf("Hex: %s", hex);

#ifdef _WIN32
    HGLOBAL globalHandle = GlobalAlloc(GMEM_MOVEABLE, outputLength);
    memcpy(GlobalLock(globalHandle), hex, outputLength);

    GlobalUnlock(globalHandle);
    OpenClipboard(0);
    EmptyClipboard();
    SetClipboardData(CF_TEXT, globalHandle);
    CloseClipboard();
#endif

    return 0;
}
