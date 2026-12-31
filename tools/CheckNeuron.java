import java.nio.file.Files;
import java.nio.file.Path;
import org.projectcardinal.neuron.StageData;

class CheckNeuron {
    public static void main(String[] args) throws Exception {
        var stage = StageData.Companion.decode(Files.readAllBytes(Path.of(args[0])));
        var panel = stage.getPanels().getFirst();
        if (!"subpar_prompt".equals(panel.get("id").getAsString()) ||
                !"dialogue".equals(panel.get("template").getAsString()) ||
                !panel.getAsJsonArray("rows").get(1).getAsJsonObject().get("action").getAsString().startsWith("sp_"))
            throw new AssertionError("Neuron did not decode the expected dialogue");
        System.out.println("PASS Brain frame -> Neuron StageData.decode");
    }
}
