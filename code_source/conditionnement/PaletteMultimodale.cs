using System;
using System.Diagnostics;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Text;
using System.Threading;
using System.Windows.Forms;

internal static class PaletteMultimodale
{
    private const string PayloadVersion = "__PAYLOAD_VERSION__";
    private const string ResourceName = "Payload.zip";

    [STAThread]
    private static int Main(string[] args)
    {
        bool checkOnly = args.Length == 1 && args[0] == "--check";
        if (args.Length > 0 && !checkOnly)
        {
            MessageBox.Show("Cette application ne prend pas d'arguments.", "Palette multimodale",
                MessageBoxButtons.OK, MessageBoxIcon.Information);
            return 2;
        }

        using (var singleInstance = new Mutex(false, "Local\\PaletteMultimodaleSingleExe"))
        {
            bool acquired;
            try
            {
                acquired = singleInstance.WaitOne(0);
            }
            catch (AbandonedMutexException)
            {
                acquired = true;
            }

            if (!acquired)
            {
                MessageBox.Show("L'application est déjà ouverte.", "Palette multimodale",
                    MessageBoxButtons.OK, MessageBoxIcon.Information);
                return 0;
            }

            try
            {
                string folder = Path.Combine(
                    Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                    "PaletteMultimodale");
                ExtractPayloadIfNeeded(folder);

                if (checkOnly)
                    return RunCheck(folder);

                return RunApplication(folder);
            }
            catch (Exception ex)
            {
                MessageBox.Show("Impossible de démarrer l'application.\r\n\r\n" + ex.Message,
                    "Palette multimodale", MessageBoxButtons.OK, MessageBoxIcon.Error);
                return 1;
            }
        }
    }

    private static void ExtractPayloadIfNeeded(string folder)
    {
        Directory.CreateDirectory(folder);
        string versionFile = Path.Combine(folder, ".bundle-version");
        string python = Path.Combine(folder, "runtime", "python.exe");
        string app = Path.Combine(folder, "app.py");

        if (File.Exists(versionFile) && File.Exists(python) && File.Exists(app) &&
            File.ReadAllText(versionFile, Encoding.ASCII) == PayloadVersion)
            return;

        using (Stream payload = Assembly.GetExecutingAssembly().GetManifestResourceStream(ResourceName))
        {
            if (payload == null)
                throw new InvalidOperationException("Les fichiers intégrés sont introuvables.");

            using (var archive = new ZipArchive(payload, ZipArchiveMode.Read))
            {
                string root = Path.GetFullPath(folder) + Path.DirectorySeparatorChar;
                foreach (ZipArchiveEntry entry in archive.Entries)
                {
                    string destination = Path.GetFullPath(Path.Combine(folder, entry.FullName));
                    if (!destination.StartsWith(root, StringComparison.OrdinalIgnoreCase))
                        throw new InvalidDataException("Chemin de fichier invalide dans le package.");

                    if (entry.FullName.EndsWith("/", StringComparison.Ordinal) ||
                        entry.FullName.EndsWith("\\", StringComparison.Ordinal))
                    {
                        Directory.CreateDirectory(destination);
                        continue;
                    }

                    Directory.CreateDirectory(Path.GetDirectoryName(destination));
                    using (Stream input = entry.Open())
                    using (var output = new FileStream(destination, FileMode.Create, FileAccess.Write))
                        input.CopyTo(output);
                }
            }
        }

        string temporaryVersionFile = versionFile + ".tmp";
        File.WriteAllText(temporaryVersionFile, PayloadVersion, Encoding.ASCII);
        if (File.Exists(versionFile))
            File.Delete(versionFile);
        File.Move(temporaryVersionFile, versionFile);
    }

    private static int RunCheck(string folder)
    {
        string python = Path.Combine(folder, "runtime", "python.exe");
        var start = new ProcessStartInfo(python,
            "-X utf8 -u \"" + Path.Combine(folder, "verifier_runtime.py") + "\"");
        start.WorkingDirectory = folder;
        start.UseShellExecute = false;
        start.CreateNoWindow = true;
        start.RedirectStandardOutput = true;
        start.RedirectStandardError = true;

        using (Process child = Process.Start(start))
        {
            string output = child.StandardOutput.ReadToEnd();
            string error = child.StandardError.ReadToEnd();
            child.WaitForExit();
            if (child.ExitCode != 0)
            {
                MessageBox.Show(output + error, "Échec de la vérification",
                    MessageBoxButtons.OK, MessageBoxIcon.Error);
                return child.ExitCode;
            }
            return 0;
        }
    }

    private static int RunApplication(string folder)
    {
        string sra = Path.Combine(folder, "sra5.exe");
        var speechStart = new ProcessStartInfo(sra,
            "-b 127.255.255.255:2010 -g multimodal.grxml -p on");
        speechStart.WorkingDirectory = folder;
        speechStart.UseShellExecute = false;
        speechStart.CreateNoWindow = true;
        speechStart.WindowStyle = ProcessWindowStyle.Hidden;

        using (Process speech = Process.Start(speechStart))
        {
            Thread.Sleep(1000);
            if (speech.HasExited)
            {
                MessageBox.Show(
                    "Le moteur de reconnaissance vocale n'a pas démarré correctement. " +
                    "L'application va s'ouvrir sans commande vocale.",
                    "Reconnaissance vocale indisponible",
                    MessageBoxButtons.OK, MessageBoxIcon.Warning);
            }

            int exitCode;
            try
            {
                exitCode = RunPythonApp(folder);
            }
            finally
            {
                if (!speech.HasExited)
                {
                    speech.Kill();
                    speech.WaitForExit();
                }
            }
            return exitCode;
        }
    }

    private static int RunPythonApp(string folder)
    {
        string python = Path.Combine(folder, "runtime", "python.exe");
        string logPath = Path.Combine(folder, "application.log");
        var start = new ProcessStartInfo(python,
            "-X utf8 -u \"" + Path.Combine(folder, "app.py") + "\"");
        start.WorkingDirectory = folder;
        start.UseShellExecute = false;
        start.CreateNoWindow = true;
        start.RedirectStandardOutput = true;
        start.RedirectStandardError = true;
        start.EnvironmentVariables["PYTHONUTF8"] = "1";

        using (var log = new StreamWriter(logPath, false, new UTF8Encoding(false)))
        using (Process child = Process.Start(start))
        {
            child.OutputDataReceived += (sender, eventArgs) =>
            {
                if (eventArgs.Data != null)
                    lock (log) { log.WriteLine(eventArgs.Data); log.Flush(); }
            };
            child.ErrorDataReceived += (sender, eventArgs) =>
            {
                if (eventArgs.Data != null)
                    lock (log) { log.WriteLine(eventArgs.Data); log.Flush(); }
            };
            child.BeginOutputReadLine();
            child.BeginErrorReadLine();
            child.WaitForExit();
            child.WaitForExit();

            if (child.ExitCode != 0)
            {
                MessageBox.Show("L'application s'est arrêtée avec une erreur. Consultez le journal :\r\n" +
                    logPath, "Erreur de l'application",
                    MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
            return child.ExitCode;
        }
    }
}
