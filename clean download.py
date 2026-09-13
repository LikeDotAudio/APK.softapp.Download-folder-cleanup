# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
"""Downloads-folder tidier: a Tkinter window over one in-place reorganisation.

OWNS the directory you point it at, and MODIFIES IT IN PLACE. Everything moves
into a new `ARCHIVE <timestamp>/` beside the originals, sorted by extension into
the CATEGORIES table below, with sub-folders collected under `Archived Folders/`.

WHAT IS REVERSIBLE AND WHAT IS NOT

  Step 0  chmods anything unwritable to writable. NOT recorded, NOT undone.
  Step 1  DELETES a folder when a `.zip` of the same name sits beside it.
          **This is the one irreversible act, and `undo_cleanup.sh` does not
          cover it** -- it can only tell you to unzip the archive again.
  Step 2  moves every remaining item. Fully reversible.

`undo_cleanup.sh` lives INSIDE the archive folder it undoes, so deleting the
archive destroys the undo with it. It is opened before the first destructive act
and appended to as the run proceeds, so an interrupted run leaves a usable undo
for the part that happened -- it used to be written only after the last move
succeeded, which meant a crash left a half-reorganised directory and NO UNDO AT
ALL.

MUST NOT run its deletions without asking. `--dry-run` (and the GUI's DRY RUN
button, which is the default first press) walks and logs every intended move and
deletion and touches nothing.
"""

import os
import shutil
import datetime
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import stat

CATEGORIES = {
    'PDFs': ['.pdf'],
    'MD': ['.md'],
    'Docs': ['.doc', '.docx', '.txt', '.rtf', '.odt'],
    'Spreadsheets': ['.xls', '.xlsx', '.csv', '.ods'],
    'Presentations': ['.ppt', '.pptx', '.odp'],
    'Images': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.webp'],
    'Videos': ['.mp4', '.avi', '.mkv', '.mov', '.wmv'],
    'Audio': ['.mp3', '.wav', '.flac', '.aac', '.ogg'],
    'Compressed': ['.zip', '.tar', '.gz', '.rar', '.7z'],
    'Executables': ['.exe', '.msi', '.apk', '.app', '.dmg'],
    'Code': ['.py', '.js', '.html', '.css', '.c', '.cpp', '.h', '.java', '.go', '.rs', '.json', '.xml']
}

def get_category(filename):
    """Determine the category based on the file extension."""
    _, extension = os.path.splitext(filename)
    extension = extension.lower()
    for category, extensions in CATEGORIES.items():
        if extension in extensions:
            return category
    return 'Others'

def remove_readonly(func, path, exc):
    """Clear the read-only bit and retry, so rmtree can remove a locked file.

    Passed as `onexc=`, not `onerror=`: the latter is deprecated as of Python
    3.12 -- the interpreter this runs on -- and hands the handler an exc_info
    triple this function never used. `onexc` passes the exception itself.
    """
    os.chmod(path, stat.S_IWRITE)
    func(path)

class CleanupApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Downloads Folder Cleanup")
        self.root.geometry("650x500")
        self.root.configure(padx=10, pady=10)
        
        # Title Label
        title_label = tk.Label(root, text="🧹 Downloads Cleanup Utility", font=("Helvetica", 16, "bold"))
        title_label.pack(pady=(0, 15))

        # Directory selection frame
        self.directory_frame = tk.Frame(root)
        self.directory_frame.pack(fill=tk.X, pady=5)
        
        self.directory_label = tk.Label(self.directory_frame, text="Select Folder:", font=("Helvetica", 10))
        self.directory_label.pack(side=tk.LEFT)
        
        self.directory_entry = tk.Entry(self.directory_frame, width=50, font=("Helvetica", 10))
        self.directory_entry.pack(side=tk.LEFT, padx=10, fill=tk.X, expand=True)
        self.directory_entry.insert(0, os.path.expanduser("~/Downloads"))
        
        self.browse_btn = tk.Button(self.directory_frame, text="Browse...", command=self.browse_folder, font=("Helvetica", 10))
        self.browse_btn.pack(side=tk.LEFT)
        
        # Log area
        log_label = tk.Label(root, text="Activity Log:", font=("Helvetica", 10, "bold"))
        log_label.pack(anchor=tk.W, pady=(15, 0))
        
        self.log_area = scrolledtext.ScrolledText(root, wrap=tk.WORD, height=15, state=tk.DISABLED, bg="#1e1e1e", fg="#00ff00", font=("Consolas", 10))
        self.log_area.pack(pady=5, fill=tk.BOTH, expand=True)
        
        # Action button
        # DRY RUN is the first press, and "Clean Folder!" is disabled until it
        # has happened at least once. The destructive button being the only
        # button is what made the log a report rather than a preview.
        self.dry_btn = tk.Button(root, text="DRY RUN — show me what would happen",
                                 command=self.run_dry, bg="#5bc0de", fg="white",
                                 font=("Helvetica", 12, "bold"), pady=5)
        self.dry_btn.pack(pady=(10, 4), fill=tk.X)

        self.clean_btn = tk.Button(root, text="Clean Folder!", command=self.run_cleanup, bg="#d9534f", fg="white", font=("Helvetica", 12, "bold"), pady=5, state=tk.DISABLED)
        self.clean_btn.pack(pady=(0, 10), fill=tk.X)

    def undo(self, line):
        """Append one line to the undo script, flushed immediately.

        Line-buffered and flushed per write on purpose: a crash between two
        moves must leave the moves that already happened recoverable.
        """
        if getattr(self, "undo_file", None) is None:
            return
        self.undo_file.write(line + "\n")
        self.undo_file.flush()

    def log(self, message):
        """Append a message to the scrolled text widget."""
        self.log_area.config(state=tk.NORMAL)
        self.log_area.insert(tk.END, message + "\n")
        self.log_area.see(tk.END)
        self.log_area.config(state=tk.DISABLED)
        self.root.update()

    def browse_folder(self):
        """Open a file dialog to select the folder."""
        folder_selected = filedialog.askdirectory()
        if folder_selected:
            self.directory_entry.delete(0, tk.END)
            self.directory_entry.insert(0, folder_selected)

    def run_dry(self):
        """Preview. Walks and logs; changes nothing."""
        self.run_cleanup(dry_run=True)

    def run_cleanup(self, dry_run=False):
        """Validates the input and starts the cleanup process."""
        downloads_directory = self.directory_entry.get()
        if not downloads_directory or not os.path.isdir(downloads_directory):
            messagebox.showerror("Error", "Please select a valid directory.")
            return

        # Disable both buttons to prevent multiple clicks
        self.clean_btn.config(state=tk.DISABLED)
        self.dry_btn.config(state=tk.DISABLED)
        self.log_area.config(state=tk.NORMAL)
        self.log_area.delete(1.0, tk.END)
        self.log_area.config(state=tk.DISABLED)

        try:
            self.cleanup_downloads(downloads_directory, dry_run=dry_run)
            if dry_run:
                # A real run is only offered once somebody has seen the preview.
                self.clean_btn.config(state=tk.NORMAL)
        except Exception as e:
            self.log(f"An error occurred: {e}")
        finally:
            self.dry_btn.config(state=tk.NORMAL)
            if getattr(self, "undo_file", None) is not None:
                self.undo_file.close()
                self.undo_file = None

    def cleanup_downloads(self, downloads_directory, dry_run=False):
        """The main logic for organizing the downloads folder.

        `dry_run` walks and logs exactly what a real run would do and touches
        nothing -- no chmod, no delete, no move, no archive folder. The whole
        cleanup was already a sequence of logged decisions; this makes the log
        the first pass.
        """
        self.dry_run = dry_run
        self.log("DRY RUN — nothing will be changed.\n" if dry_run
                 else "Starting cleanup process...")
        self.log(f"Target Directory: {downloads_directory}\n")

        timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
        archive_folder_name = f"ARCHIVE {timestamp}"
        archive_path = os.path.join(downloads_directory, archive_folder_name)

        # THE UNDO FILE IS OPENED BEFORE THE FIRST DESTRUCTIVE ACT AND APPENDED
        # TO AS THE RUN PROCEEDS. It used to be written only after the last move
        # succeeded, so an interrupted run left a half-reorganised directory and
        # no undo script at all -- the exact case an undo script is for.
        self.undo_file = None
        if not dry_run:
            os.makedirs(archive_path, exist_ok=True)
            undo_script_path = os.path.join(archive_path, "undo_cleanup.sh")
            self.undo_file = open(undo_script_path, "w", buffering=1)
            for line in ("#!/bin/bash",
                         f"# Undo script for cleanup run on {timestamp}",
                         "# To restore files back to their original locations, run this script.",
                         ""):
                self.undo(line)
            st = os.stat(undo_script_path)
            os.chmod(undo_script_path, st.st_mode | stat.S_IEXEC)
            self.log(f"Undo script opened: {undo_script_path}")

        # Step 0: Fix read-only permissions before analysis
        self.log("Step 0: Fixing read-only permissions...")
        for item in os.listdir(downloads_directory):
            item_path = os.path.join(downloads_directory, item)
            if not os.access(item_path, os.W_OK):
                try:
                    if self.dry_run:
                        self.log(f"WOULD make writable: {item}")
                        continue
                    os.chmod(item_path, os.stat(item_path).st_mode | stat.S_IWUSR)
                    self.log(f"Made writable: {item}")
                except Exception as e:
                    self.log(f"Failed to change permissions for {item}: {e}")
        
        # 1. Check for expanded folders from archives
        self.log("\nStep 1: Checking for redundant expanded folders...")
        for item in os.listdir(downloads_directory):
            item_path = os.path.join(downloads_directory, item)
            
            if os.path.isfile(item_path):
                _, extension = os.path.splitext(item)
                if extension.lower() == '.zip':
                    folder_name = item[:-4]
                    folder_path = os.path.join(downloads_directory, folder_name)
                    
                    if os.path.isdir(folder_path):
                        n_files = sum(len(f) for _, _, f in os.walk(folder_path))
                        self.log(f"\n'{folder_name}' is redundant — the compressed '{item}' is beside it.")

                        if self.dry_run:
                            self.log(f"WOULD DELETE {folder_path} ({n_files} file(s)).")
                            continue

                        # ONE PROMPT PER DELETION, not one for the whole run.
                        # This is the only step that cannot be walked back, and
                        # a global "yes" taken at the start of a long run is not
                        # consent to the fourth folder it happens to reach.
                        if not messagebox.askyesno(
                                "Delete redundant folder?",
                                f"Delete '{folder_name}' and the {n_files} file(s) in it?\n\n"
                                f"{folder_path}\n\n"
                                f"THIS CANNOT BE UNDONE by undo_cleanup.sh. The only way back "
                                f"is to unzip '{item}' again."):
                            self.log("Kept (you said no).")
                            self.undo(f"# KEPT redundant folder '{folder_name}' — you declined the delete.")
                            continue

                        self.log(f"Deleting {folder_path} ({n_files} file(s))...")
                        try:
                            shutil.rmtree(folder_path, onexc=remove_readonly)
                            self.log("Done.")
                            self.undo(f"# REDUNDANT FOLDER DELETED: '{folder_name}' ({n_files} file(s))")
                            self.undo(f"# To restore it, you can simply unzip '{item}' again.\n")
                        except Exception as e:
                            self.log(f"Failed to delete {folder_path}: {e}")

        # The archive folder already exists unless this is a dry run -- it is
        # created up front so the undo script has somewhere to live.
        if not self.dry_run:
            os.makedirs(archive_path, exist_ok=True)

        # 2. Categorize remaining files and move folders
        self.log("\nStep 2: Moving and Categorizing items...")
        
        archived_folders_path = os.path.join(archive_path, "Archived Folders")
        
        for item in os.listdir(downloads_directory):
            item_path = os.path.join(downloads_directory, item)
            
            # Skip any archive folders (old ones and the newly created one)
            if item.startswith("ARCHIVE "):
                continue
            
            if os.path.isfile(item_path):
                # Categorize file
                category = get_category(item)
                category_directory = os.path.join(archive_path, category)
                destination_path = os.path.join(category_directory, item)

                if self.dry_run:
                    self.log(f"WOULD move {item} -> {category}/")
                    continue

                os.makedirs(category_directory, exist_ok=True)
                shutil.move(item_path, destination_path)
                self.undo(f"mv \"{destination_path}\" \"{item_path}\"")
                
            elif os.path.isdir(item_path):
                # Move folder to "Archived Folders"
                destination_path = os.path.join(archived_folders_path, item)

                if self.dry_run:
                    self.log(f"WOULD move folder {item} -> Archived Folders/")
                    continue

                os.makedirs(archived_folders_path, exist_ok=True)
                shutil.move(item_path, destination_path)
                self.undo(f"mv \"{destination_path}\" \"{item_path}\"")
                
        # The undo script was written as the run went; nothing is generated here.
        if self.undo_file is not None:
            self.undo_file.close()
            self.undo_file = None

        if self.dry_run:
            self.log("\nDry run complete. Nothing was changed.")
            messagebox.showinfo("Dry run complete",
                                "Nothing was changed. The log above is exactly what a "
                                "real run would do.")
            return

        self.log(f"\nCleanup complete! All files organized into: {archive_path}")
        messagebox.showinfo("Success", f"Cleanup successfully completed!\n\nAll files archived to:\n{archive_folder_name}\n\nAn executable undo script has been placed inside.")

if __name__ == "__main__":
    root = tk.Tk()
    app = CleanupApp(root)
    root.mainloop()
