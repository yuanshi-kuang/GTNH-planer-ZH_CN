package com.gtnhplanner.compat;

/** Replacement for {@code GuiUsageRecipe.openRecipeGui(String, Object...)} (issue #3 / #6). */
public final class SafeUsageRecipe {

    private SafeUsageRecipe() {}

    public static boolean openRecipeGui(String handler, Object... args) {
        return SafeOpen.open("codechicken.nei.recipe.GuiUsageRecipe", handler, args);
    }
}
