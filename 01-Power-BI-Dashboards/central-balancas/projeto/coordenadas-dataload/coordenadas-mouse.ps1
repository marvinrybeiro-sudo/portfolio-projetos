# Caixa com as coordenadas do mouse ao lado do cursor.
#   F8  = mostra / oculta
#   F9  = copia "*ML(X,Y)" para a area de transferencia
#   F10 = fecha o script
# Abrir com coordenadas-mouse.bat (usa -STA, necessario para a area de transferencia).

Add-Type -ReferencedAssemblies System.Windows.Forms, System.Drawing -TypeDefinition @"
using System;
using System.Drawing;
using System.Runtime.InteropServices;
using System.Windows.Forms;

namespace Coord {
    public class Overlay : Form {
        public Label Lbl = new Label();
        public Overlay() {
            FormBorderStyle = FormBorderStyle.None;
            ShowInTaskbar = false;
            TopMost = true;
            StartPosition = FormStartPosition.Manual;
            AutoSize = true;
            AutoSizeMode = AutoSizeMode.GrowAndShrink;
            BackColor = Color.FromArgb(22, 50, 71);
            Lbl.AutoSize = true;
            Lbl.ForeColor = Color.White;
            Lbl.Font = new Font("Consolas", 12f, FontStyle.Bold);
            Lbl.Padding = new Padding(8, 4, 8, 4);
            Controls.Add(Lbl);
        }
        protected override bool ShowWithoutActivation { get { return true; } }
        protected override CreateParams CreateParams {
            get {
                CreateParams cp = base.CreateParams;
                // TOOLWINDOW | NOACTIVATE | TRANSPARENT (clique passa) | TOPMOST
                cp.ExStyle |= 0x80 | 0x08000000 | 0x20 | 0x8;
                return cp;
            }
        }
    }

    public class Hot : NativeWindow {
        [DllImport("user32.dll")] static extern bool RegisterHotKey(IntPtr h, int id, uint mod, uint vk);
        [DllImport("user32.dll")] static extern bool UnregisterHotKey(IntPtr h, int id);
        [DllImport("user32.dll")] static extern bool SetProcessDPIAware();

        Overlay box = new Overlay();
        Timer tm = new Timer();
        bool visivel = false;

        public Hot() {
            CreateHandle(new CreateParams());
            RegisterHotKey(Handle, 1, 0, 0x77); // F8
            RegisterHotKey(Handle, 2, 0, 0x78); // F9
            RegisterHotKey(Handle, 3, 0, 0x79); // F10
            tm.Interval = 15;
            tm.Tick += delegate { Atualiza(); };
        }

        void Atualiza() {
            Point p = Cursor.Position;
            box.Lbl.Text = string.Format("X: {0}   Y: {1}", p.X, p.Y);
            Size s = box.Size;
            Rectangle tela = Screen.FromPoint(p).Bounds;
            int x = p.X + 20, y = p.Y + 25;
            if (x + s.Width > tela.Right) x = p.X - 20 - s.Width;
            if (y + s.Height > tela.Bottom) y = p.Y - 25 - s.Height;
            box.Location = new Point(x, y);
        }

        protected override void WndProc(ref Message m) {
            if (m.Msg == 0x312) {
                int id = m.WParam.ToInt32();
                if (id == 1) {
                    visivel = !visivel;
                    if (visivel) { Atualiza(); box.Show(); tm.Start(); }
                    else { tm.Stop(); box.Hide(); }
                } else if (id == 2) {
                    Point p = Cursor.Position;
                    try { Clipboard.SetText("*ML(" + p.X + "," + p.Y + ")"); } catch { }
                } else if (id == 3) {
                    UnregisterHotKey(Handle, 1);
                    UnregisterHotKey(Handle, 2);
                    UnregisterHotKey(Handle, 3);
                    Application.Exit();
                }
            }
            base.WndProc(ref m);
        }

        public static void Run() {
            // De proposito NAO chama SetProcessDPIAware(): assim X/Y saem na mesma escala
            // dos programas antigos (como o Dataload), e nao em pixels fisicos do monitor.
            Application.EnableVisualStyles();
            new Hot();
            Application.Run();
        }
    }
}
"@

[Coord.Hot]::Run()
