package com.gtnhplanner.ui.card;

import com.gtnhplanner.data.flowchart.balancer.UpToReason;

/** Chinese status words for the card footer and the overview rail. */
public final class ReasonWords {
    private ReasonWords() {
    }

    public static String word(UpToReason reason) {
        if (reason == null) {
            return "";
        }
        if (reason == UpToReason.FULL) {
            return "\u6ee1\u4ea7";
        }
        if (reason == UpToReason.BOTTLENECK) {
            return "\u74f6\u9888";
        }
        if (reason == UpToReason.STARVED) {
            return "\u7f3a\u6599";
        }
        if (reason == UpToReason.CLOGGED) {
            return "\u5835\u585e";
        }
        if (reason == UpToReason.UNUSED) {
            return "\u95f2\u7f6e";
        }
        if (reason == UpToReason.LIMITED) {
            return "\u53d7\u9650";
        }
        return "";
    }

    public static void main(String[] args) {
        for (UpToReason reason : UpToReason.values()) {
            System.out.println(reason.name() + "=" + word(reason));
        }
    }
}
