using System;
using System.Diagnostics;
using System.IO;

// Lanceur natif Windows. Le code Python du depot reste inchange.
internal static class PaletteMultimodale
{
    private static int Main(string[] args)
    {
        string folder = AppDomain.CurrentDomain.BaseDirectory;
        string python = Path.Combine(folder, "runtime", "python.exe");
        string script = "app.py";
        string extra = "";
        if (args.Length > 0 && args[0] == "--probe")
        {
            script = "ivyprobe.py";
            extra = " -b 127.255.255.255:2010 \"(.*)\"";
        }
        else if (args.Length > 0 && args[0] == "--check")
        {
            script = "verifier_runtime.py";
        }
        else if (args.Length > 0)
        {
            Console.Error.WriteLine("Usage : PaletteMultimodale.exe [--probe | --check]");
            return 2;
        }
        try
        {
            var start = new ProcessStartInfo(python, "-X utf8 -u \"" + Path.Combine(folder, script) + "\"" + extra);
            start.WorkingDirectory = folder;
            start.UseShellExecute = false;
            start.EnvironmentVariables["PYTHONUTF8"] = "1";
            using (Process child = Process.Start(start))
            {
                child.WaitForExit();
                return child.ExitCode;
            }
        }
        catch (Exception ex)
        {
            Console.Error.WriteLine("Lancement impossible : " + ex.Message);
            Console.Error.WriteLine("Extraire tout le dossier avant de lancer cet executable.");
            return 1;
        }
    }
}
