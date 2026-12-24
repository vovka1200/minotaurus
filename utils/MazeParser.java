import java.io.*;
import java.util.*;
import net.minecraft.SharedConstants;
import net.minecraft.commands.*;
import net.minecraft.commands.arguments.ValidationWrapper;
import net.minecraft.data.registries.VanillaRegistries;
import net.minecraft.server.Bootstrap;
import net.minecraft.server.permissions.LevelBasedPermissionSet;
import net.minecraft.util.ProblemReporter;
import net.minecraft.world.flag.FeatureFlags;

// One JVM for the entire sweep. Each request contains a line count and that many lines.
class MazeParser {
    public static void main(String[] args) throws Exception {
        var out = System.out;
        SharedConstants.tryDetectVersion();
        Bootstrap.bootStrap();
        var flags = FeatureFlags.DEFAULT_FLAGS;
        var lookup = VanillaRegistries.createReloadableLookup(VanillaRegistries.createWorldLookup());
        var box = Commands.createVanilla(Commands.CommandSelection.INTEGRATED,
                                         CommandBuildContext.simple(flags)).parseBox();
        var input = new BufferedReader(new InputStreamReader(System.in, "UTF-8"));
        out.println("@@READY");
        String header;
        while ((header = input.readLine()) != null) {
            var validation = new ValidationWrapper.Provider.Collecting();
            var context = new ParseContext.Simple(LevelBasedPermissionSet.GAMEMASTER, lookup, flags, validation);
            int size = Integer.parseInt(header);
            String error = "";
            for (int i = 1; i <= size; i++) {
                String line = input.readLine().strip();
                if (line.isEmpty() || line.startsWith("#") || !error.isEmpty()) continue;
                try {
                    box.parse(line, context).unpack();
                } catch (Exception ex) {
                    error = "line " + i + " " + ex;
                }
            }
            var problems = new ProblemReporter.Collector();
            validation.validateAll(problems);
            if (problems.hasErrors()) error += problems.getReport();
            out.println("@@RESULT " + error.replaceAll("\\R", " "));
        }
        System.exit(0);
    }
}
