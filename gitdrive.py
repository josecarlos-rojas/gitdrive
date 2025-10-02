#!/usr/bin/env python3
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
import os
import shutil
import threading
import subprocess
import json
from pathlib import Path

class RepoSyncGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Sincronizador Avanzado - Drive + GitHub")
        self.root.geometry("800x600")
        
        # Variables
        self.drive_folder = tk.StringVar()
        self.local_folder = tk.StringVar()
        self.sync_direction = tk.StringVar(value="pull_drive")
        self.ignore_folders = []
        self.github_repo_path = tk.StringVar()
        
        # Cargar configuración previa si existe
        self.load_config()
        
        self.setup_ui()
    
    def setup_ui(self):
        # Frame principal con pestañas
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Pestaña 1: Sincronización Google Drive
        drive_frame = ttk.Frame(notebook, padding="10")
        notebook.add(drive_frame, text="Google Drive Sync")
        
        # Pestaña 2: Sincronización GitHub
        github_frame = ttk.Frame(notebook, padding="10")
        notebook.add(github_frame, text="GitHub Sync")
        
        self.setup_drive_tab(drive_frame)
        self.setup_github_tab(github_frame)
    
    def setup_drive_tab(self, parent):
        parent.columnconfigure(1, weight=1)
        
        # Título
        title_label = ttk.Label(parent, text="Sincronización Google Drive", 
                               font=('Arial', 14, 'bold'))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Descripción
        desc_label = ttk.Label(parent, 
                              text="⚠️  Solo sincroniza archivos NO de código (.txt, .csv, .xlsx, documentos, etc.)",
                              foreground="blue")
        desc_label.grid(row=1, column=0, columnspan=3, pady=(0, 10))
        
        # Selección de carpetas
        ttk.Label(parent, text="Carpeta Google Drive:").grid(row=2, column=0, sticky=tk.W, pady=5)
        drive_entry = ttk.Entry(parent, textvariable=self.drive_folder, width=50)
        drive_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5, padx=(5, 0))
        ttk.Button(parent, text="Examinar", 
                  command=self.browse_drive_folder).grid(row=2, column=2, pady=5, padx=(5, 0))
        
        ttk.Label(parent, text="Carpeta Local:").grid(row=3, column=0, sticky=tk.W, pady=5)
        local_entry = ttk.Entry(parent, textvariable=self.local_folder, width=50)
        local_entry.grid(row=3, column=1, sticky=(tk.W, tk.E), pady=5, padx=(5, 0))
        ttk.Button(parent, text="Examinar", 
                  command=self.browse_local_folder).grid(row=3, column=2, pady=5, padx=(5, 0))
        
        # Gestión de carpetas ignoradas
        ttk.Label(parent, text="Carpetas ignoradas:").grid(row=4, column=0, sticky=tk.W, pady=10)
        
        ignore_frame = ttk.Frame(parent)
        ignore_frame.grid(row=4, column=1, columnspan=2, sticky=tk.W, pady=10)
        
        ttk.Button(ignore_frame, text="Agregar Carpeta a Ignorar", 
                  command=self.add_ignore_folder).pack(side=tk.LEFT)
        ttk.Button(ignore_frame, text="Ver Carpetas Ignoradas", 
                  command=self.show_ignore_folders).pack(side=tk.LEFT, padx=(10, 0))
        ttk.Button(ignore_frame, text="Limpiar Lista", 
                  command=self.clear_ignore_folders).pack(side=tk.LEFT, padx=(10, 0))
        
        # Dirección de sincronización
        ttk.Label(parent, text="Dirección de sincronización:").grid(row=5, column=0, sticky=tk.W, pady=10)
        
        direction_frame = ttk.Frame(parent)
        direction_frame.grid(row=5, column=1, columnspan=2, sticky=tk.W, pady=10)
        
        ttk.Radiobutton(direction_frame, text="PULL: Drive → Local", 
                       variable=self.sync_direction, value="pull_drive").pack(side=tk.LEFT)
        ttk.Radiobutton(direction_frame, text="PUSH: Local → Drive", 
                       variable=self.sync_direction, value="push_drive").pack(side=tk.LEFT, padx=(20, 0))
        
        # Botones de acción
        button_frame = ttk.Frame(parent)
        button_frame.grid(row=6, column=0, columnspan=3, pady=20)
        
        ttk.Button(button_frame, text="Sincronizar Ahora", 
                  command=self.start_sync).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Verificar Diferencias", 
                  command=self.check_differences).pack(side=tk.LEFT, padx=10)
        
        # Área de estado
        status_frame = ttk.LabelFrame(parent, text="Estado - Google Drive", padding="5")
        status_frame.grid(row=7, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        status_frame.columnconfigure(0, weight=1)
        status_frame.rowconfigure(0, weight=1)
        
        self.status_text_drive = tk.Text(status_frame, height=8, width=80)
        scrollbar_drive = ttk.Scrollbar(status_frame, orient="vertical", command=self.status_text_drive.yview)
        self.status_text_drive.configure(yscrollcommand=scrollbar_drive.set)
        
        self.status_text_drive.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar_drive.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        parent.rowconfigure(7, weight=1)
    
    def setup_github_tab(self, parent):
        parent.columnconfigure(1, weight=1)
        
        # Título
        title_label = ttk.Label(parent, text="Sincronización GitHub - Comandos Completos", 
                               font=('Arial', 14, 'bold'))
        title_label.grid(row=0, column=0, columnspan=4, pady=(0, 10))
        
        # Selección de repositorio
        ttk.Label(parent, text="Ruta del Repositorio Local:").grid(row=1, column=0, sticky=tk.W, pady=5)
        repo_entry = ttk.Entry(parent, textvariable=self.github_repo_path, width=50)
        repo_entry.grid(row=1, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5, padx=(5, 0))
        ttk.Button(parent, text="Examinar", 
                  command=self.browse_github_folder).grid(row=1, column=3, pady=5, padx=(5, 0))
        
        # Frame para botones de Git organizados por categorías
        categories_frame = ttk.Frame(parent)
        categories_frame.grid(row=2, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=10)
        
        # Categoría 1: Configuración Inicial
        init_frame = ttk.LabelFrame(categories_frame, text="Configuración Inicial", padding="5")
        init_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        ttk.Button(init_frame, text="Git INIT", 
                  command=self.git_init, width=15).pack(pady=2)
        ttk.Button(init_frame, text="Conectar Remoto", 
                  command=self.git_remote_add, width=15).pack(pady=2)
        ttk.Button(init_frame, text="Ver Remotos", 
                  command=self.git_remote_show, width=15).pack(pady=2)
        
        # Categoría 2: Operaciones Básicas
        basic_frame = ttk.LabelFrame(categories_frame, text="Operaciones Básicas", padding="5")
        basic_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        ttk.Button(basic_frame, text="Git STATUS", 
                  command=self.github_status, width=15).pack(pady=2)
        ttk.Button(basic_frame, text="Git ADD + COMMIT", 
                  command=self.git_commit, width=15).pack(pady=2)
        ttk.Button(basic_frame, text="Git PULL", 
                  command=self.github_pull, width=15).pack(pady=2)
        ttk.Button(basic_frame, text="Git PUSH", 
                  command=self.github_push, width=15).pack(pady=2)
        
        # Categoría 3: Ramas (Branches)
        branch_frame = ttk.LabelFrame(categories_frame, text="Gestión de Ramas", padding="5")
        branch_frame.grid(row=0, column=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        ttk.Button(branch_frame, text="Ver Ramas", 
                  command=self.git_branch_list, width=15).pack(pady=2)
        ttk.Button(branch_frame, text="Nueva Rama", 
                  command=self.git_branch_create, width=15).pack(pady=2)
        ttk.Button(branch_frame, text="Cambiar Rama", 
                  command=self.git_checkout, width=15).pack(pady=2)
        ttk.Button(branch_frame, text="Merge Rama", 
                  command=self.git_merge, width=15).pack(pady=2)
        
        # Categoría 4: Historial y Cambios
        history_frame = ttk.LabelFrame(categories_frame, text="Historial y Cambios", padding="5")
        history_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        ttk.Button(history_frame, text="Log (Oneline)", 
                  command=self.git_log_oneline, width=15).pack(pady=2)
        ttk.Button(history_frame, text="Log Detallado", 
                  command=self.git_log_detailed, width=15).pack(pady=2)
        ttk.Button(history_frame, text="Ver Cambios", 
                  command=self.git_show_changes, width=15).pack(pady=2)
        ttk.Button(history_frame, text="Revertir Commit", 
                  command=self.git_revert, width=15).pack(pady=2)
        
        # Categoría 5: Operaciones Avanzadas
        advanced_frame = ttk.LabelFrame(categories_frame, text="Operaciones Avanzadas", padding="5")
        advanced_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        ttk.Button(advanced_frame, text="Git STASH", 
                  command=self.git_stash, width=15).pack(pady=2)
        ttk.Button(advanced_frame, text="Aplicar STASH", 
                  command=self.git_stash_apply, width=15).pack(pady=2)
        ttk.Button(advanced_frame, text="Reset Suave", 
                  command=self.git_reset_soft, width=15).pack(pady=2)
        ttk.Button(advanced_frame, text="Reset Duro", 
                  command=self.git_reset_hard, width=15).pack(pady=2)
        
        # Categoría 6: Limpieza y Mantenimiento
        cleanup_frame = ttk.LabelFrame(categories_frame, text="Limpieza", padding="5")
        cleanup_frame.grid(row=1, column=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        ttk.Button(cleanup_frame, text="Limpiar Archivos", 
                  command=self.git_clean, width=15).pack(pady=2)
        ttk.Button(cleanup_frame, text="Eliminar Rama", 
                  command=self.git_branch_delete, width=15).pack(pady=2)
        ttk.Button(cleanup_frame, text="Forzar PUSH", 
                  command=self.git_push_force, width=15).pack(pady=2)
        
        # Comandos personalizados (para casos especiales)
        ttk.Label(parent, text="Comando Git personalizado:").grid(row=3, column=0, sticky=tk.W, pady=10)
        
        self.custom_command = tk.StringVar()
        command_frame = ttk.Frame(parent)
        command_frame.grid(row=3, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        
        command_entry = ttk.Entry(command_frame, textvariable=self.custom_command, width=40)
        command_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Button(command_frame, text="Ejecutar", 
                  command=self.execute_custom_command).pack(side=tk.LEFT, padx=(10, 0))
        
        # Área de estado GitHub
        status_frame_github = ttk.LabelFrame(parent, text="Estado - GitHub", padding="5")
        status_frame_github.grid(row=4, column=0, columnspan=4, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        status_frame_github.columnconfigure(0, weight=1)
        status_frame_github.rowconfigure(0, weight=1)
        
        self.status_text_github = tk.Text(status_frame_github, height=12, width=90)
        scrollbar_github = ttk.Scrollbar(status_frame_github, orient="vertical", command=self.status_text_github.yview)
        self.status_text_github.configure(yscrollcommand=scrollbar_github.set)
        
        self.status_text_github.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar_github.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        parent.rowconfigure(4, weight=1)
        categories_frame.columnconfigure(0, weight=1)
        categories_frame.columnconfigure(1, weight=1)
        categories_frame.columnconfigure(2, weight=1)
    
    # ... (los métodos de Google Drive se mantienen igual hasta should_ignore)

    def log_message_drive(self, message):
        self.status_text_drive.insert(tk.END, f"{message}\n")
        self.status_text_drive.see(tk.END)
        self.root.update()
    
    def log_message_github(self, message):
        self.status_text_github.insert(tk.END, f"{message}\n")
        self.status_text_github.see(tk.END)
        self.root.update()
    
    def browse_drive_folder(self):
        folder = filedialog.askdirectory(title="Seleccionar carpeta de Google Drive")
        if folder:
            self.drive_folder.set(folder)
            self.save_config()
    
    def browse_local_folder(self):
        folder = filedialog.askdirectory(title="Seleccionar carpeta local")
        if folder:
            self.local_folder.set(folder)
            self.save_config()
    
    def browse_github_folder(self):
        folder = filedialog.askdirectory(title="Seleccionar repositorio GitHub local")
        if folder:
            self.github_repo_path.set(folder)
            self.save_config()
    
    def add_ignore_folder(self):
        folder = simpledialog.askstring("Ignorar Carpeta", "Nombre de la carpeta a ignorar (ej: 'temp_files', 'backups'):")
        if folder and folder not in self.ignore_folders:
            self.ignore_folders.append(folder)
            self.save_config()
            messagebox.showinfo("Carpeta Ignorada", f"Se agregó '{folder}' a la lista de carpetas ignoradas")
    
    def show_ignore_folders(self):
        if self.ignore_folders:
            folders_text = "\n".join([f"• {folder}" for folder in self.ignore_folders])
            messagebox.showinfo("Carpetas Ignoradas", f"Carpetas en la lista de ignoradas:\n\n{folders_text}")
        else:
            messagebox.showinfo("Carpetas Ignoradas", "No hay carpetas en la lista de ignoradas")
    
    def clear_ignore_folders(self):
        self.ignore_folders = []
        self.save_config()
        messagebox.showinfo("Lista Limpiada", "Se limpió la lista de carpetas ignoradas")


    ###########
    
    def should_ignore(self, path):
        # Archivos de código a IGNORAR
        code_extensions = {
            '.py', '.pyc', '.pyo', '.pyd', '.ipynb',
            '.R', '.Rmd', '.r', '.rmd',
            '.html', '.css', '.js', '.jsx', '.ts', '.tsx', '.vue', '.php',
            '.java', '.c', '.cpp', '.h', '.hpp', '.cs',
            '.rb', '.go', '.rs', '.swift', '.kt', '.scala',
            '.json', '.xml', '.yaml', '.yml', '.toml', '.ini', '.cfg',
            '.md', '.rst', '.sql', '.db', '.sqlite'
        }
        
        # Carpetas del sistema a ignorar
        system_folders = {'.git', '__pycache__', '.vscode', '.idea', 'node_modules', 
                         '.DS_Store', 'Thumbs.db', 'venv', 'env', '.env'}
        
        # Agregar carpetas personalizadas a ignorar
        custom_ignore_folders = set(self.ignore_folders)
        all_ignore_folders = system_folders | custom_ignore_folders
        
        # Ignorar carpetas del sistema y personalizadas
        if path.is_dir():
            if path.name in all_ignore_folders:
                return True
        
        # Ignorar archivos de código por extensión
        if path.is_file():
            if path.suffix.lower() in code_extensions:
                return True
        
        return False

    def start_sync(self):
        if not self.drive_folder.get() or not self.local_folder.get():
            messagebox.showerror("Error", "Por favor, selecciona ambas carpetas")
            return
        
        thread = threading.Thread(target=self.perform_sync)
        thread.daemon = True
        thread.start()
    
    def perform_sync(self):
        try:
            self.log_message_drive("=== INICIANDO SINCRONIZACIÓN GOOGLE DRIVE ===")
            self.log_message_drive("⚠️  Ignorando archivos de código y carpetas personalizadas")
            
            if self.ignore_folders:
                self.log_message_drive(f"📁 Carpetas ignoradas: {', '.join(self.ignore_folders)}")
            
            drive_path = Path(self.drive_folder.get())
            local_path = Path(self.local_folder.get())
            
            if not drive_path.exists():
                self.log_message_drive(f"ERROR: No existe la carpeta Drive: {drive_path}")
                return
            
            if not local_path.exists():
                self.log_message_drive(f"Creando carpeta local: {local_path}")
                local_path.mkdir(parents=True)
            
            if self.sync_direction.get() == "pull_drive":
                self.sync_folders(drive_path, local_path, "Drive → Local")
            else:
                self.sync_folders(local_path, drive_path, "Local → Drive")
            
            self.log_message_drive("=== SINCRONIZACIÓN COMPLETADA ===")
            
        except Exception as e:
            self.log_message_drive(f"ERROR durante la sincronización: {str(e)}")


    def sync_folders(self, source_path, target_path, direction):
        self.log_message_drive(f"Sincronizando: {direction}")
        self.log_message_drive("Buscando archivos auxiliares...")
        
        files_synced = 0
        for item in source_path.rglob('*'):
            # VERIFICAR PRIMERO si debemos ignorar este item
            if self.should_ignore(item):
                # Si es un directorio ignorado, saltar completamente
                if item.is_dir():
                    continue
            
            relative_path = item.relative_to(source_path)
            target_item = target_path / relative_path
            
            # Verificar si alguna parte de la ruta contiene carpetas ignoradas
            should_skip = False
            for part in relative_path.parts:
                if part in self.ignore_folders:
                    should_skip = True
                    break
            
            if should_skip:
                continue
            
            if item.is_dir():
                if not target_item.exists():
                    self.log_message_drive(f"Creando directorio: {relative_path}")
                    target_item.mkdir(parents=True, exist_ok=True)
            else:
                files_synced += 1
                self.sync_file(item, target_item, relative_path)
        
        if files_synced == 0:
            self.log_message_drive("No se encontraron archivos auxiliares para sincronizar")
        else:
            self.log_message_drive(f"Total de archivos auxiliares procesados: {files_synced}")

    # ... (los métodos restantes de Google Drive se mantienen igual)

    def sync_file(self, source_file, target_file, relative_path):
        if not target_file.exists():
            shutil.copy2(source_file, target_file)
            self.log_message_drive(f"➕ Nuevo archivo: {relative_path}")
        else:
            source_mtime = source_file.stat().st_mtime
            target_mtime = target_file.stat().st_mtime
            
            if source_mtime > target_mtime:
                shutil.copy2(source_file, target_file)
                self.log_message_drive(f"📝 Actualizado: {relative_path}")
            elif source_mtime < target_mtime:
                self.log_message_drive(f"⚠️  Conflicto: {relative_path} (más reciente en destino)")
            else:
                self.log_message_drive(f"✓ Sincronizado: {relative_path}")
    
    def check_differences(self):
        if not self.drive_folder.get() or not self.local_folder.get():
            messagebox.showerror("Error", "Por favor, selecciona ambas carpetas")
            return
        
        thread = threading.Thread(target=self.perform_diff_check)
        thread.daemon = True
        thread.start()
    
    def perform_diff_check(self):
        try:
            self.log_message_drive("=== VERIFICANDO DIFERENCIAS ===")
            self.log_message_drive("⚠️  Solo verificando archivos auxiliares")
            
            drive_path = Path(self.drive_folder.get())
            local_path = Path(self.local_folder.get())
            
            if not drive_path.exists() or not local_path.exists():
                self.log_message_drive("ERROR: Una o ambas carpetas no existen")
                return
            
            drive_files = self.get_file_list(drive_path)
            local_files = self.get_file_list(local_path)
            
            all_files = set(drive_files.keys()) | set(local_files.keys())
            differences = []
            
            for file in sorted(all_files):
                drive_info = drive_files.get(file)
                local_info = local_files.get(file)
                
                if drive_info and not local_info:
                    differences.append(f"📁 Solo en Drive: {file}")
                elif local_info and not drive_info:
                    differences.append(f"📁 Solo en Local: {file}")
                elif drive_info and local_info:
                    if drive_info['mtime'] > local_info['mtime']:
                        differences.append(f"🔄 Drive más reciente: {file}")
                    elif local_info['mtime'] > drive_info['mtime']:
                        differences.append(f"🔄 Local más reciente: {file}")
            
            if differences:
                for diff in differences:
                    self.log_message_drive(diff)
                self.log_message_drive(f"\nSe encontraron {len(differences)} diferencias")
            else:
                self.log_message_drive("✅ Las carpetas están sincronizadas")
                
        except Exception as e:
            self.log_message_drive(f"ERROR durante la verificación: {str(e)}")
    
    def get_file_list(self, folder_path):
        file_dict = {}
        for item in folder_path.rglob('*'):
            if self.should_ignore(item) or item.is_dir():
                continue
            relative_path = item.relative_to(folder_path)
            file_dict[str(relative_path)] = {
                'mtime': item.stat().st_mtime,
                'size': item.stat().st_size
            }
        return file_dict

    #############

    # ========== NUEVOS MÉTODOS GITHUB MEJORADOS ==========
    
    def run_git_command(self, command, repo_path=None):
        """Ejecuta un comando git y retorna la salida"""
        if not repo_path:
            repo_path = self.github_repo_path.get()
        
        if not repo_path or not Path(repo_path).exists():
            return "ERROR: Ruta del repositorio no válida"
        
        try:
            result = subprocess.run(
                ['git'] + command,
                cwd=repo_path,
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='ignore'
            )
            output = result.stdout if result.stdout else result.stderr
            return output.strip()
        except Exception as e:
            return f"ERROR ejecutando git: {str(e)}"
    
    # Configuración Inicial
    def git_init(self):
        if not self.github_repo_path.get():
            messagebox.showerror("Error", "Por favor, selecciona la ruta del repositorio")
            return
        
        thread = threading.Thread(target=self.perform_git_init)
        thread.daemon = True
        thread.start()
    
    def perform_git_init(self):
        self.log_message_github("=== INICIANDO REPOSITORIO GIT ===")
        output = self.run_git_command(['init'])
        self.log_message_github(output)
        self.log_message_github("✅ Repositorio Git inicializado")
    
    def git_remote_add(self):
        if not self.github_repo_path.get():
            messagebox.showerror("Error", "Por favor, selecciona la ruta del repositorio")
            return
        
        remote_name = simpledialog.askstring("Remote", "Nombre del remote (ej: 'origin'):", initialvalue="origin")
        if not remote_name:
            return
        
        remote_url = simpledialog.askstring("URL del Remote", "URL del repositorio remoto (GitHub):")
        if not remote_url:
            return
        
        thread = threading.Thread(target=self.perform_git_remote_add, args=(remote_name, remote_url))
        thread.daemon = True
        thread.start()
    
    def perform_git_remote_add(self, remote_name, remote_url):
        self.log_message_github(f"=== CONECTANDO CON REMOTO: {remote_name} ===")
        output = self.run_git_command(['remote', 'add', remote_name, remote_url])
        if output:
            self.log_message_github(output)
        else:
            self.log_message_github(f"✅ Remote '{remote_name}' agregado correctamente")
    
    def git_remote_show(self):
        self.log_message_github("=== MOSTRANDO REMOTOS ===")
        output = self.run_git_command(['remote', '-v'])
        self.log_message_github(output if output else "No hay remotos configurados")
    
    # Operaciones Básicas
    def git_commit(self):
        if not self.github_repo_path.get():
            messagebox.showerror("Error", "Por favor, selecciona la ruta del repositorio")
            return
        
        commit_msg = simpledialog.askstring("Commit", "Mensaje del commit:")
        if not commit_msg:
            return
        
        thread = threading.Thread(target=self.perform_git_commit, args=(commit_msg,))
        thread.daemon = True
        thread.start()
    
    def perform_git_commit(self, commit_msg):
        self.log_message_github("=== HACIENDO COMMIT ===")
        
        # Add todos los cambios
        output_add = self.run_git_command(['add', '.'])
        if output_add:
            self.log_message_github(output_add)
        
        # Commit
        output_commit = self.run_git_command(['commit', '-m', commit_msg])
        self.log_message_github(output_commit if output_commit else "✅ Commit realizado correctamente")
    
    def github_pull(self):
        self.log_message_github("=== HACIENDO PULL ===")
        output = self.run_git_command(['pull'])
        self.log_message_github(output if output else "✅ Pull completado")
    
    def github_push(self):
        self.log_message_github("=== HACIENDO PUSH ===")
        output = self.run_git_command(['push'])
        self.log_message_github(output if output else "✅ Push completado")
    
    def github_status(self):
        self.log_message_github("=== GIT STATUS ===")
        output = self.run_git_command(['status'])
        self.log_message_github(output if output else "Repositorio limpio")
    
    # Gestión de Ramas
    def git_branch_list(self):
        self.log_message_github("=== LISTANDO RAMAS ===")
        output = self.run_git_command(['branch', '-a'])
        self.log_message_github(output if output else "No hay ramas")
    
    def git_branch_create(self):
        branch_name = simpledialog.askstring("Nueva Rama", "Nombre de la nueva rama:")
        if not branch_name:
            return
        
        thread = threading.Thread(target=self.perform_git_branch_create, args=(branch_name,))
        thread.daemon = True
        thread.start()
    
    def perform_git_branch_create(self, branch_name):
        self.log_message_github(f"=== CREANDO RAMA: {branch_name} ===")
        output = self.run_git_command(['checkout', '-b', branch_name])
        self.log_message_github(output if output else f"✅ Rama '{branch_name}' creada y seleccionada")
    
    def git_checkout(self):
        branch_name = simpledialog.askstring("Cambiar Rama", "Nombre de la rama:")
        if not branch_name:
            return
        
        thread = threading.Thread(target=self.perform_git_checkout, args=(branch_name,))
        thread.daemon = True
        thread.start()
    
    def perform_git_checkout(self, branch_name):
        self.log_message_github(f"=== CAMBIANDO A RAMA: {branch_name} ===")
        output = self.run_git_command(['checkout', branch_name])
        self.log_message_github(output if output else f"✅ Cambiado a rama '{branch_name}'")
    
    def git_merge(self):
        branch_name = simpledialog.askstring("Merge", "Rama a mergear en la actual:")
        if not branch_name:
            return
        
        thread = threading.Thread(target=self.perform_git_merge, args=(branch_name,))
        thread.daemon = True
        thread.start()
    
    def perform_git_merge(self, branch_name):
        self.log_message_github(f"=== MERGEANDO RAMA: {branch_name} ===")
        output = self.run_git_command(['merge', branch_name])
        self.log_message_github(output if output else f"✅ Merge de '{branch_name}' completado")
    
    # Historial y Cambios
    def git_log_oneline(self):
        self.log_message_github("=== HISTORIAL (ONELINE) ===")
        output = self.run_git_command(['log', '--oneline', '-10'])
        self.log_message_github(output if output else "No hay commits")
    
    def git_log_detailed(self):
        self.log_message_github("=== HISTORIAL DETALLADO ===")
        output = self.run_git_command(['log', '-5'])
        self.log_message_github(output if output else "No hay commits")
    
    def git_show_changes(self):
        self.log_message_github("=== CAMBIOS ACTUALES ===")
        output = self.run_git_command(['diff'])
        self.log_message_github(output if output else "No hay cambios pendientes")
    
    def git_revert(self):
        commit_hash = simpledialog.askstring("Revertir Commit", "Hash del commit a revertir:")
        if not commit_hash:
            return
        
        thread = threading.Thread(target=self.perform_git_revert, args=(commit_hash,))
        thread.daemon = True
        thread.start()
    
    def perform_git_revert(self, commit_hash):
        self.log_message_github(f"=== REVERTIENDO COMMIT: {commit_hash} ===")
        output = self.run_git_command(['revert', commit_hash])
        self.log_message_github(output if output else f"✅ Commit {commit_hash} revertido")
    
    # Operaciones Avanzadas
    def git_stash(self):
        stash_message = simpledialog.askstring("Stash", "Mensaje para el stash (opcional):")
        thread = threading.Thread(target=self.perform_git_stash, args=(stash_message,))
        thread.daemon = True
        thread.start()
    
    def perform_git_stash(self, message):
        self.log_message_github("=== GUARDANDO CAMBIOS EN STASH ===")
        if message:
            output = self.run_git_command(['stash', 'push', '-m', message])
        else:
            output = self.run_git_command(['stash', 'push'])
        self.log_message_github(output if output else "✅ Cambios guardados en stash")
    
    def git_stash_apply(self):
        self.log_message_github("=== APLICANDO STASH ===")
        output = self.run_git_command(['stash', 'apply'])
        self.log_message_github(output if output else "✅ Stash aplicado")
    
    def git_reset_soft(self):
        commit_hash = simpledialog.askstring("Reset Suave", "Hash del commit (o HEAD~1):", initialvalue="HEAD~1")
        if not commit_hash:
            return
        
        thread = threading.Thread(target=self.perform_git_reset, args=(commit_hash, '--soft'))
        thread.daemon = True
        thread.start()
    
    def git_reset_hard(self):
        if messagebox.askyesno("Confirmar", "⚠️  ¿Estás seguro? Esto eliminará todos los cambios no commitados"):
            commit_hash = simpledialog.askstring("Reset Duro", "Hash del commit (o HEAD~1):", initialvalue="HEAD~1")
            if commit_hash:
                thread = threading.Thread(target=self.perform_git_reset, args=(commit_hash, '--hard'))
                thread.daemon = True
                thread.start()
    
    def perform_git_reset(self, commit_hash, mode):
        self.log_message_github(f"=== RESET {mode.upper()} A: {commit_hash} ===")
        output = self.run_git_command(['reset', mode, commit_hash])
        self.log_message_github(output if output else f"✅ Reset {mode} completado")
    
    # Limpieza
    def git_clean(self):
        if messagebox.askyesno("Confirmar", "¿Eliminar archivos no trackeados?"):
            self.log_message_github("=== LIMPIANDO ARCHIVOS NO TRACKEADOS ===")
            output = self.run_git_command(['clean', '-fd'])
            self.log_message_github(output if output else "✅ Limpieza completada")
    
    def git_branch_delete(self):
        branch_name = simpledialog.askstring("Eliminar Rama", "Nombre de la rama a eliminar:")
        if not branch_name:
            return
        
        thread = threading.Thread(target=self.perform_git_branch_delete, args=(branch_name,))
        thread.daemon = True
        thread.start()
    
    def perform_git_branch_delete(self, branch_name):
        self.log_message_github(f"=== ELIMINANDO RAMA: {branch_name} ===")
        output = self.run_git_command(['branch', '-D', branch_name])
        self.log_message_github(output if output else f"✅ Rama '{branch_name}' eliminada")
    
    def git_push_force(self):
        if messagebox.askyesno("Confirmar", "⚠️  ¿Forzar push? Esto puede sobreescribir cambios remotos"):
            self.log_message_github("=== FORZANDO PUSH ===")
            output = self.run_git_command(['push', '--force'])
            self.log_message_github(output if output else "✅ Push forzado completado")
    
    # Comando personalizado
    def execute_custom_command(self):
        command = self.custom_command.get().strip()
        if not command:
            messagebox.showerror("Error", "Por favor, ingresa un comando")
            return
        
        thread = threading.Thread(target=self.perform_custom_command, args=(command,))
        thread.daemon = True
        thread.start()
    
    def perform_custom_command(self, command):
        self.log_message_github(f"=== EJECUTANDO: git {command} ===")
        command_parts = command.split()
        output = self.run_git_command(command_parts)
        self.log_message_github(output if output else "Comando ejecutado (sin salida)")
    
    # ... (los métodos save_config, load_config, etc. se mantienen igual)

    def save_config(self):
        config = {
            'drive_folder': self.drive_folder.get(),
            'local_folder': self.local_folder.get(),
            'github_repo_path': self.github_repo_path.get(),
            'ignore_folders': self.ignore_folders
        }
        config_file = Path.home() / '.repo_sync_config.json'
        try:
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Error guardando configuración: {e}")
    
    def load_config(self):
        config_file = Path.home() / '.repo_sync_config.json'
        try:
            if config_file.exists():
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self.drive_folder.set(config.get('drive_folder', ''))
                    self.local_folder.set(config.get('local_folder', ''))
                    self.github_repo_path.set(config.get('github_repo_path', ''))
                    self.ignore_folders = config.get('ignore_folders', [])
        except:
            pass
    
    def clear_config(self):
        self.drive_folder.set("")
        self.local_folder.set("")
        self.github_repo_path.set("")
        self.ignore_folders = []
        config_file = Path.home() / '.repo_sync_config.json'
        try:
            if config_file.exists():
                config_file.unlink()
        except:
            pass



    ######

def main():
    root = tk.Tk()
    app = RepoSyncGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()