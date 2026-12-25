package com.gtnhplanner.compat;

import codechicken.nei.recipe.Recipe;

/** Replacement for {@code GuiRecipe.openTargetRecipe(RecipeId)} (issue #3 / #6). */
public final class SafeTargetRecipe {

    private SafeTargetRecipe() {}

    public static int openTargetRecipe(Recipe.RecipeId recipeId) {
        return SafeOpen.target(recipeId);
    }
}
