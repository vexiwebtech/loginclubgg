# Minimize the console window this script shares (the worker's cmd window), so it can never sit on
# top of ClubGG and block the live view / screen capture. Also park its restore position on the
# secondary display (physical x>=1920), so a restored console never appears in the whole-screen
# live view of the primary display.
try {
    Add-Type -Name ConsoleWin -Namespace HL -MemberDefinition @'
[DllImport("kernel32.dll")] public static extern System.IntPtr GetConsoleWindow();
[DllImport("user32.dll")] public static extern bool ShowWindow(System.IntPtr hWnd, int nCmdShow);
[DllImport("user32.dll")] public static extern System.IntPtr SetThreadDpiAwarenessContext(System.IntPtr ctx);
[DllImport("user32.dll")] public static extern bool GetWindowPlacement(System.IntPtr hWnd, ref WINDOWPLACEMENT wp);
[DllImport("user32.dll")] public static extern bool SetWindowPlacement(System.IntPtr hWnd, ref WINDOWPLACEMENT wp);
[StructLayout(LayoutKind.Sequential)] public struct POINT { public int X, Y; }
[StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
[StructLayout(LayoutKind.Sequential)] public struct WINDOWPLACEMENT {
    public int length; public int flags; public int showCmd;
    public POINT ptMin; public POINT ptMax; public RECT rc; }
'@
    $h = [HL.ConsoleWin]::GetConsoleWindow()
    if ($h -ne [System.IntPtr]::Zero) {
        try {
            # Per-monitor-aware thread so the rect below is in physical pixels.
            [void][HL.ConsoleWin]::SetThreadDpiAwarenessContext([System.IntPtr](-4))
            $wp = New-Object HL.ConsoleWin+WINDOWPLACEMENT
            $wp.length = [System.Runtime.InteropServices.Marshal]::SizeOf($wp)
            if ([HL.ConsoleWin]::GetWindowPlacement($h, [ref]$wp)) {
                $r = New-Object HL.ConsoleWin+RECT   # nested struct: assign a whole new RECT (setting
                $r.Left = 2000; $r.Top = 40; $r.Right = 3100; $r.Bottom = 700   # $wp.rc.Left edits a copy)
                $wp.rc = $r
                $wp.showCmd = 6   # SW_MINIMIZE
                [void][HL.ConsoleWin]::SetWindowPlacement($h, [ref]$wp)
            }
        } catch { }
        [void][HL.ConsoleWin]::ShowWindow($h, 6)  # 6 = SW_MINIMIZE (fallback / ensure)
    }
} catch { }
