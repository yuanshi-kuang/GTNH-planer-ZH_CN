package com.gtnhplanner.compat;

import java.lang.reflect.Field;
import java.lang.reflect.Method;

/** Shared logic for wrapping NEI recipe-screen entry points (issue #3 / #6). */
final class SafeOpen {

    private SafeOpen() {}

    static boolean open(String neiClass, String handler, Object[] args) {
        try {
            Class<?> owner = Class.forName(neiClass);
            Method open = owner.getMethod("openRecipeGui", String.class, Object[].class);
            Object result = open.invoke(null, handler, args);
            boolean ok = Boolean.TRUE.equals(result);
            if (ok) {
                armPlannerReturn();
            }
            return ok;
        } catch (Throwable t) {
            throw new RuntimeException(t);
        }
    }

    static int target(Object recipeId) {
        try {
            Class<?> recipeIdClass = Class.forName("codechicken.nei.recipe.Recipe$RecipeId");
            Class<?> owner = Class.forName("codechicken.nei.recipe.GuiRecipe");
            Method open = owner.getMethod("openTargetRecipe", recipeIdClass);
            int result = ((Integer) open.invoke(null, recipeId)).intValue();
            armPlannerReturn();
            return result;
        } catch (Throwable t) {
            throw new RuntimeException(t);
        }
    }

    /** Replace the freshly opened NEI GuiRecipe's prevGui with a fresh Planner return screen. */
    private static void armPlannerReturn() {
        try {
            Class<?> mcClass = Class.forName("net.minecraft.client.Minecraft");
            Object mc = mcClass.getMethod("func_71410_x").invoke(null);
            Object current;
            try {
                current = mcClass.getField("field_71462_r").get(mc);
            } catch (NoSuchFieldException e) {
                current = mcClass.getField("currentScreen").get(mc);
            }
            if (current == null) {
                return;
            }
            Field prevGui = null;
            for (Class<?> c = current.getClass(); c != null && prevGui == null; c = c.getSuperclass()) {
                try {
                    prevGui = c.getDeclaredField("prevGui");
                } catch (NoSuchFieldException ignored) {
                    // keep walking up
                }
            }
            if (prevGui == null) {
                return;
            }
            prevGui.setAccessible(true);
            if (prevGui.getType().isAssignableFrom(PlannerReturn.class)) {
                prevGui.set(current, new PlannerReturn());
            }
        } catch (Throwable ignored) {
            // Best effort: if anything is unexpected, leave NEI's original prevGui untouched.
        }
    }
}
