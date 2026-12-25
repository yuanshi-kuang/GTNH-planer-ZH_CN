package com.gtnhplanner.compat;

/** Replacement for {@code GuiCraftingRecipe.openRecipeGui(String, Object...)} (issue #3 / #6). */
public final class SafeCraftRecipe {

    private SafeCraftRecipe() {}

    public static boolean openRecipeGui(String handler, Object... args) {
        return SafeOpen.open("codechicken.nei.recipe.GuiCraftingRecipe", handler, args);
    }
}
