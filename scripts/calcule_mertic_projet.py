import subprocess
import os
import shutil
import time
def run_command(command, cwd=None):
    try:
        result = subprocess.run(command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=cwd)
        print(result.stdout)
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"Command '{e.cmd}' returned with error (code {e.returncode}): {e.stderr}")
        return None

'''def add_source_files_to_project(project_path, source_files_path):
    for root, dirs, files in os.walk(source_files_path):
        for file in files:
            file_path = os.path.join(root, file)
            run_command(['und', 'add', file_path, project_path])'''

def add_source_files_to_project(project_path, source_files_path):
    file_paths = []
    for root, dirs, files in os.walk(source_files_path):
        for file in files:
            file_path = os.path.join(root, file)
            file_paths.append(file_path)
    
    if file_paths:
        # Construct a single command to add all files
        command = ['und', 'add'] + file_paths + [project_path]
        run_command(command)

def calculate_metrics(understand_path, project_path, output_file):
    os.chdir(understand_path)

    #setting metrics
    run_command(['und', 'settings','-metrics','all',project_path])

    # Analyze the project
    print('Analyse du projet')
    run_command(['und', 'analyze', project_path])

    # Extract metrics and save to CSV
    run_command(['und','metrics',project_path])
    
    metrics_output = run_command(['und','metrics',project_path])
    if metrics_output:
        with open(output_file, 'w') as file:
            file.write(metrics_output)
        print(f"Metrics extracted to {output_file}")

def delete_project_directory(project_dir):
    try:
        shutil.rmtree(project_dir)
        print(f'Projet Understand supprimé : {project_dir}')
    except OSError as e:
        print(f'Erreur lors de la suppression du projet Understand : {e}')

def main():
    understand_path = 'C:\\Program Files\\SciTools\\bin\\pc-win64'  # Remplacez par le chemin de l'outil Understand
    base_dir = 'C:\\Users\\Admin\\Documents\\data_memoire\\fichier_paquage\\0fbb6009eb6a8efe63b7e3f3b4b886dc54bb2326'
    before_commit_dir = os.path.join(base_dir, 'before_commit')
    after_commit_dir = os.path.join(base_dir, 'after_commit')

    before_project_dir = os.path.join(base_dir, 'before_project.und')
    after_project_dir = os.path.join(base_dir, 'after_project.und')

    before_project_path = os.path.join(base_dir, 'before_project.und')
    after_project_path = os.path.join(base_dir, 'after_project.und')
    
    before_output_file = os.path.join(base_dir, 'before_commit_metrics.csv')
    after_output_file = os.path.join(base_dir, 'after_commit_metrics.csv')
    
    os.chdir(understand_path)
    
    # Create the Understand projects
    print('Creation des projets')
    run_command(['und', 'create', '-languages', 'all', before_project_path])
    run_command(['und', 'create', '-languages', 'all', after_project_path])
    
    # Add source files to the projects
    print('Ajout des fichiers au projet avant le commit')
    add_source_files_to_project(before_project_path, before_commit_dir)
    
    print('Ajout des fichiers au projet après le commit')
    add_source_files_to_project(after_project_path, after_commit_dir)
    
    # Calculate metrics for before commit
    print('Calcul des métriques pour avant le commit')
    calculate_metrics(understand_path, before_project_path, before_output_file)
    
    # Calculate metrics for after commit
    print('Calcul des métriques pour après le commit')
    calculate_metrics(understand_path, after_project_path, after_output_file)

    # Delete the Understand project directories
    print('Suppression des projets Understand')
    delete_project_directory(before_project_dir)
    delete_project_directory(after_project_dir)

if __name__ == "__main__":
    main()
