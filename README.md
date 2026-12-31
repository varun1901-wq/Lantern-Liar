# Lantern Liar

Lantern Liar is a small platform game made with Python. Move through 75 rooms, avoid traps, and try to reach the end.

This guide is written for a first-time user on Windows. You do not need to convert the music or install a separate Pygame extension.

## What is in this folder?

- `lantern_liar.py` is the game. It runs on its own; there is no separate launcher file.
- `music.mp3` is the game's background music. The game plays this MP3 directly.
- `requirements.txt` lists the Python packages the game needs.
- `README.md` is this guide.

Keep `music.mp3` in the same folder as `lantern_liar.py`. If the MP3 is missing, the game displays a warning and runs without background music.

## Before you start

You need:

- Windows 10 or later.
- Python 3.10 or newer.
- An internet connection for installing the packages.
- A computer with a desktop so the game can open a window.

## Step 1: Install Python

1. Download Python from [python.org/downloads](https://www.python.org/downloads/).
2. Run the installer. On its first screen, check **Add python.exe to PATH**, then finish installing.
3. Close and reopen your code editor if it is already open.
4. Open PowerShell or Command Prompt and enter:

   ```powershell
   python --version
   ```

5. Press Enter. It should show Python 3.10 or newer.

If Windows says that `python` is not recognized, try this command instead:

```powershell
py -3 --version
```

If that shows a version, use `py -3` instead of `python` in the commands below. If neither command works, install Python again and make sure **Add python.exe to PATH** is checked.

## Step 2: Install Visual Studio Code and its Python extension

1. Download and install [Visual Studio Code](https://code.visualstudio.com/).
2. Open VS Code.
3. Select the **Extensions** icon on the left (the icon made of small squares).
4. Search for **Python** and install **Python**, published by Microsoft.
5. If VS Code offers to install **Pylance**, published by Microsoft, install it too. Pylance provides helpful code completion, but is not required to run the game.

You do not need a separate extension for Pygame.

## Step 3: Open the game folder in VS Code

1. In VS Code, choose **File > Open Folder...**.
2. Select the `Lantern Liar` folder. Choose the folder that contains both `lantern_liar.py` and `requirements.txt`.
3. If VS Code asks whether you trust the folder, choose **Trust**.
4. In the file list on the left, check that you can see `lantern_liar.py`.

## Step 4: Open the VS Code terminal

1. Choose **Terminal > New Terminal** from the top menu.
2. The terminal opens at the bottom of the VS Code window.
3. Because you opened the project folder, the terminal should automatically start in the correct folder.

If the terminal is in a different folder, reopen the correct project folder using **File > Open Folder...**, then open a new terminal.

## Step 5: Install the game packages

In the VS Code terminal, enter this command and press Enter:

```powershell
python -m pip install -r requirements.txt
```

Wait for it to finish. This installs the packages needed to run the game. You only need to install them once for this Python installation.

If you used `py -3 --version` in Step 1 because `python` was not recognized, use this install command instead:

```powershell
py -3 -m pip install -r requirements.txt
```

## Step 6: Choose Python in VS Code

1. Press **Ctrl+Shift+P**.
2. Type **Python: Select Interpreter** and select that command.
3. Select the Python 3.10-or-newer version that you used to install the packages. If you are not sure, choose the version printed by the version check in Step 1.

## Step 7: Start the game

In the same VS Code terminal, enter this command and press Enter:

```powershell
python lantern_liar.py --windowed
```

The game should open in a window. Leave the terminal open while you play.

If you used `py -3` for the version check and package installation, run this instead:

```powershell
py -3 lantern_liar.py --windowed
```

To run fullscreen instead of windowed, use `--fullscreen` in the command. For example:

```powershell
python lantern_liar.py --fullscreen
```

When you want to play again, open the `Lantern Liar` folder in VS Code, open a new terminal, and run the start command again. You do not need to reinstall the packages each time.

## Run using PyCharm instead

PyCharm is another Python development environment. You can use it to open and run the same Lantern Liar project without changing the game code.

### Step 1: Download and install PyCharm

1. Open the official [PyCharm download page](https://www.jetbrains.com/pycharm/download/).
2. Download the Windows `.exe` installer.
3. Run the downloaded installer.
4. Follow the installation wizard and keep the default installation options unless you have a reason to change them.
5. Finish the installation and open PyCharm from the Windows Start menu or desktop shortcut.

**Note:** PyCharm is now offered as one unified product. Its core Python development features are available for free. You do not need to purchase a subscription to run this project.

### Step 2: Open the existing Lantern Liar project

1. Start PyCharm.
2. On the welcome screen, click **Open**.
3. Browse to the location where your `Lantern Liar` project folder is saved.
4. Select the actual `Lantern Liar` folder — the one containing `lantern_liar.py` and `requirements.txt`.
5. Click **Open**.
6. If PyCharm asks whether you trust the project, choose **Trust Project**.

Do not create a new project or copy the game into a different folder. Open the existing project folder.

### Step 3: Configure the Python interpreter

PyCharm needs to know which Python installation it should use to run the game.

1. Open **File > Settings**.
2. Go to **Project: Lantern Liar > Python Interpreter**.
3. Check the selected interpreter.
4. Choose an installed Python 3.10-or-newer interpreter if one is available.
5. If no suitable interpreter is available, use **Add Interpreter** to create a project virtual environment or select an existing Python installation.
6. Click **Apply** if needed, then **OK**.

If you create a new virtual environment, install the game packages into that environment in the next step.

### Step 4: Open the PyCharm terminal

1. Open **View > Tool Windows > Terminal**, or select the **Terminal** tab at the bottom of PyCharm.
2. The terminal should open in the project folder.
3. If it opens in a different folder, reopen the correct project folder in PyCharm.

### Step 5: Install the game packages

In the PyCharm terminal, enter:

```powershell
python -m pip install -r requirements.txt
```

Wait until the installation finishes.

This installs the required NumPy and Pygame packages into the Python environment being used by the terminal. Make sure this is the same interpreter selected for the project.

If `python` is not recognized but `py -3` works, use:

```powershell
py -3 -m pip install -r requirements.txt
```

### Step 6: Run Lantern Liar

1. In the project file list, find `lantern_liar.py`.
2. Right-click `lantern_liar.py`.
3. Select **Run 'lantern_liar'**.
4. The game should start in its default fullscreen mode.

To start the game in windowed mode instead:

1. Open the PyCharm terminal.
2. Enter:

   ```powershell
   python lantern_liar.py --windowed
   ```

3. Press Enter.

To start in fullscreen mode from the terminal, use:

```powershell
python lantern_liar.py --fullscreen
```

### Step 7: Play again

Once the project is configured, you do not need to install the packages every time.

Simply open PyCharm, open the `Lantern Liar` project and click the Run button for `lantern_liar.py`.

Keep `music.mp3` in the same folder as `lantern_liar.py` so the background music can be found.

## Run using IDLE instead

IDLE is a basic Python editor. It is included with many Python installations.

1. Open the `Lantern Liar` folder in File Explorer.
2. Click the address bar, type `powershell`, and press Enter.
3. Install the packages:

   ```powershell
   python -m pip install -r requirements.txt
   ```

   If `python` is not recognized but `py -3` works, run `py -3 -m pip install -r requirements.txt` instead.
4. Open **IDLE (Python 3.x)** from the Windows Start menu. Use the same Python version that you used for the package installation.
5. In IDLE, choose **File > Open...** and open `lantern_liar.py`.
6. Choose **Run > Run Module**, or press **F5**.

On Windows, running from IDLE uses the game's default fullscreen setting. For an easier windowed start, use the VS Code instructions above.

## Run in another editor or from PowerShell

In another editor, open the `Lantern Liar` folder and use the Python interpreter where you installed the packages. You can also open PowerShell in the project folder and use the same commands as VS Code:

```powershell
python -m pip install -r requirements.txt
python lantern_liar.py --windowed
```

Install the packages only the first time. After that, just run:

```powershell
python lantern_liar.py --windowed
```

If your computer only recognizes `py -3`, replace `python` with `py -3` in those commands.

## Controls

- **Move:** `A` and `D`, or Left and Right arrow keys.
- **Jump:** `W`, `Space`, or Up arrow.
- **Restart the room:** `R`.
- **Start or choose a menu item:** `Enter` or `Space`.
- **Pause:** `Escape` or `P`.
- **Quit:** `Q`.

Some rooms intentionally reverse the controls or hide traps. The game saves progress and deaths in a local `lantern_liar.save` file.

## Troubleshooting

### `python` or `py` is not recognized

Install Python from [python.org/downloads](https://www.python.org/downloads/). During installation, check **Add python.exe to PATH**. Close and reopen your code editor, then try `python --version` or `py -3 --version` again.

### `No module named pygame` or `No module named numpy`

The packages were not installed for the Python version running the game.

In the VS Code or PyCharm terminal, run:

```powershell
python -m pip install -r requirements.txt
```

If you start the game with `py -3`, use:

```powershell
py -3 -m pip install -r requirements.txt
```

In PyCharm, also check **File > Settings > Project: Lantern Liar > Python Interpreter**. Make sure the selected interpreter is the same environment where you installed the packages. If you changed interpreters, install the packages again for the newly selected environment.

### `requirements.txt` or `lantern_liar.py` cannot be found

The terminal is probably in the wrong folder. Open the folder that contains `lantern_liar.py` and `requirements.txt` in your editor. Then open a new terminal and try again.

### The game does not open a window

Run the game on your computer's desktop, not in a text-only remote server terminal. Try the windowed command:

```powershell
python lantern_liar.py --windowed
```

### There is no background music

Check that `music.mp3` is in the same folder as `lantern_liar.py`. The game uses the MP3 directly; it does not convert it to another format. The game can still run if the MP3 is missing.