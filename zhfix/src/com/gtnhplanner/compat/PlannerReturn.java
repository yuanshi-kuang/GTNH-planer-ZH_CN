package com.gtnhplanner.compat;

import net.minecraft.client.gui.GuiScreen;

/**
 * Lightweight screen used as NEI GuiRecipe.prevGui so that closing a NEI recipe screen
 * re-creates a fresh Planner screen instead of re-displaying the already disposed
 * ModularUI screen (issue #3 / #6, "Screen has been disposed" in BoardScreen.onResize).
 *
 * <p>On init (or first draw as fallback) it calls Planner.open() through reflection; the
 * new GuiContainerWrapper is freshly initialised by ModularUI2, so BoardScreen.onResize is safe.</p>
 */
public final class PlannerReturn extends GuiScreen {

    private boolean opened;

    private void openPlanner() {
        if (opened) {
            return;
        }
        opened = true;
        try {
            Class.forName("com.gtnhplanner.ui.Planner").getMethod("open").invoke(null);
        } catch (Throwable ignored) {
            // If reopening fails, stay on this screen instead of crashing again.
        }
    }

    @Override
    public void func_73866_w_() {
        openPlanner();
    }

    @Override
    public void func_73863_a(int mouseX, int mouseY, float partialTicks) {
        openPlanner();
    }
}
