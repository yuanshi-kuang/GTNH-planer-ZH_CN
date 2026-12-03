import com.gtnhplanner.data.flowchart.balancer.UpToReason;
import com.gtnhplanner.ui.card.ReasonWords;
public class TestRW {
  public static void main(String[] a) {
    String[][] exp = {
      {"FULL","\u6ee1\u4ea7"},{"BOTTLENECK","\u74f6\u9888"},{"STARVED","\u7f3a\u6599"},
      {"CLOGGED","\u5835\u585e"},{"UNUSED","\u95f2\u7f6e"},{"LIMITED","\u53d7\u9650"}
    };
    for (String[] e : exp) {
      UpToReason r = UpToReason.valueOf(e[0]);
      String got = ReasonWords.word(r);
      if (!got.equals(e[1])) throw new AssertionError(e[0] + " -> " + got);
    }
    System.out.println("ReasonWords OK");
  }
}
