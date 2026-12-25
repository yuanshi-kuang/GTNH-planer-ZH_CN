package com.gtnhplanner.compat;

import net.minecraft.item.ItemStack;
import net.minecraftforge.oredict.OreDictionary;

/**
 * Wildcard-aware ItemStack matching for Planner's ITEM ResourceProperty (issue #7).
 *
 * <p>GT recipes may contain items with damage {@code 32767} (OreDictionary.WILDCARD_VALUE),
 * e.g. a forge-hammer input {@code minecraft:glass@32767}. The original matchers compared
 * item + damage only, so that port could not connect to a normal {@code minecraft:glass@0}
 * port. These replacements keep the original OreDictionary fallback but treat 32767 as
 * "any damage" of the same item, and make hashes independent of damage for that case.</p>
 */
public final class SafeItems {

    /** OreDictionary.WILDCARD_VALUE in Minecraft 1.7.10. */
    public static final int WILDCARD = 32767;

    private SafeItems() {}

    private static boolean wild(ItemStack stack) {
        return stack != null && stack.func_77960_j() == WILDCARD;
    }

    private static boolean sameItem(ItemStack a, ItemStack b) {
        return a != null && b != null && a.func_77973_b() != null && a.func_77973_b() == b.func_77973_b();
    }

    /** Replacement for RecipePropertyAPI.itemsMatch (connectionChecker). */
    public static boolean match(ItemStack a, ItemStack b) {
        if (a == null || b == null) {
            return false;
        }
        if (a.func_77973_b() == null || b.func_77973_b() == null) {
            return false;
        }
        if (a.func_77969_a(b)) {
            return true;
        }
        if (sameItem(a, b) && (wild(a) || wild(b))) {
            return true;
        }
        int[] idsA = OreDictionary.getOreIDs(a);
        int[] idsB = OreDictionary.getOreIDs(b);
        if (idsA == null || idsB == null || idsA.length == 0 || idsB.length == 0) {
            return false;
        }
        for (int x : idsA) {
            for (int y : idsB) {
                if (x == y) {
                    return true;
                }
            }
        }
        return false;
    }

    /** Replacement for RecipePropertyAPI.lambda$static$2 (sameChecker). */
    public static boolean same(ItemStack a, ItemStack b) {
        if (a == null || b == null || a.func_77973_b() == null) {
            return false;
        }
        if (sameItem(a, b) && (wild(a) || wild(b))) {
            return true;
        }
        return a.func_77969_a(b) && ItemStack.func_77970_a(a, b);
    }

    /** Replacement for RecipePropertyAPI.lambda$static$3 (hashCodeExtractor): damage-independent. */
    public static int hash(ItemStack stack) {
        if (stack == null || stack.func_77973_b() == null) {
            return 0;
        }
        return 31 * stack.func_77973_b().hashCode();
    }
}
