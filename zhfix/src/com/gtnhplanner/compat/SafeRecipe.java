package com.gtnhplanner.compat;

import java.util.List;

import net.minecraft.item.ItemStack;
import net.minecraftforge.fluids.FluidStack;

import com.gtnhplanner.data.flowchart.Port;

/**
 * Null-safe helpers for {@code GTProvider.extractGTRecipe} (issue #5, GTNH 2.9.x).
 *
 * <p>GT recipes may contain null slots in {@code mInputs}, {@code mOutputs},
 * {@code mFluidInputs} and {@code mFluidOutputs}. The original code dereferenced
 * {@code mInputs[i].stackSize} / {@code mFluidInputs[i].amount} directly and added
 * {@code Port} objects even when {@code copyOf(null)} returned {@code null}.</p>
 */
public final class SafeRecipe {

    private SafeRecipe() {}

    /** @return stackSize, or 0 for a null/empty slot so the caller's {@code > 0} check skips it. */
    public static int itemCount(ItemStack stack) {
        return stack == null ? 0 : stack.field_77994_a;
    }

    /** @return fluid amount, or 0 for a null/empty slot so the caller's {@code > 0} check skips it. */
    public static int fluidAmount(FluidStack stack) {
        return stack == null ? 0 : stack.amount;
    }

    /** Drop {@code Port} objects whose resource value is null (came from a null output/input slot). */
    public static boolean addPort(List list, Object port) {
        if (port instanceof Port && ((Port<?>) port).getValue() == null) {
            return false;
        }
        list.add(port);
        return true;
    }
}
