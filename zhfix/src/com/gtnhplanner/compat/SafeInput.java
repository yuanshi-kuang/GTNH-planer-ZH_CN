package com.gtnhplanner.compat;

/**
 * NumPad support for Planner's inline numeric editor (issue #1).
 *
 * <p>InlineNumber.keyPressed(char, int) used to accept only Keyboard.getEventCharacter().
 * With GTNH's keyboard handling NumPad keys often deliver a non-printable event character,
 * so pressing NumPad 0-9 / decimal / operators was ignored. This helper keeps the original
 * character for normal keys and falls back to mapping key codes to the same characters
 * allowed by InlineNumber (digits, ., kKmMgGtTpPuUnNeE, / * + - ( )).</p>
 */
public final class SafeInput {

    private static final String EXTRA = "., kKmMgGtTpPuUnNeE/*+-()";

    private SafeInput() {}

    private static boolean allowed(char c) {
        return (c >= '0' && c <= '9') || EXTRA.indexOf(c) >= 0;
    }

    /** @return character to insert, or "" when the key should be ignored. */
    public static String valueOf(char typedChar, int keyCode) {
        char c = resolve(typedChar, keyCode);
        return c == 0 ? "" : String.valueOf(c);
    }

    private static char resolve(char typedChar, int keyCode) {
        // Prefer the actual typed character when it is one of the allowed input chars.
        if (allowed(typedChar)) {
            return typedChar;
        }
        // LWJGL2 / lwjgl3ify legacy key codes (used by Widget/Keyboard shims in GTNH).
        if (keyCode >= 181 && keyCode <= 190) {
            return (char) ('0' + (keyCode - 181)); // KEY_NUMPAD0..KEY_NUMPAD9
        }
        if (keyCode >= 320 && keyCode <= 329) {
            return (char) ('0' + (keyCode - 320)); // GLFW_KEY_KP_0..KP_9 fallback
        }
        switch (keyCode) {
            case 220: // LWJGL2 KEY_DECIMAL
            case 330: // GLFW_KEY_KP_DECIMAL
                return '.';
            case 111: // LWJGL2 KEY_DIVIDE
            case 331: // GLFW_KEY_KP_DIVIDE
                return '/';
            case 106: // LWJGL2 KEY_MULTIPLY
            case 332: // GLFW_KEY_KP_MULTIPLY
                return '*';
            case 109: // LWJGL2 KEY_SUBTRACT
            case 333: // GLFW_KEY_KP_SUBTRACT
                return '-';
            case 107: // LWJGL2 KEY_ADD
            case 334: // GLFW_KEY_KP_ADD
                return '+';
            default:
                return 0;
        }
    }
}
