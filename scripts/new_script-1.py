from time import sleep
import git, os, zipfile
import shutil
import subprocess

import pandas as pd
from github import Github
import datetime

CSV = ''
REPO = ''
USERNAME = ''
TOOL_LINK = 'C:\Program Files\SciTools\bin\pc-win64'

GIT_ACCOUNT_NAME = ''
GIT_ACCESS_KEY = ''

pause_number = 50

g = Github(GIT_ACCOUNT_NAME, GIT_ACCESS_KEY, per_page=100, timeout=100)


def check_remaining_calls():
    current_time = datetime.datetime.now()

    reset_time = datetime.datetime.fromtimestamp(g.rate_limiting_resettime) + datetime.timedelta(seconds=10)

    restart_time = reset_time - current_time

    if g.get_rate_limit().core.remaining <= pause_number:
        print(
            f'Rate limit exceeded, pausing script for {restart_time}\nPaused at {current_time} \nContinuing at {reset_time}')

        sleep(restart_time.total_seconds())
    else:
        pass


def save_repo():
    if not os.path.exists("{}".format(REPO)):
        print("Downloading source repo from Github")
        path = '{}'.format(REPO)
        git.Repo.clone_from("https://github.com/{}/{}.git".format(USERNAME, REPO), to_path=os.path.join(path))
        print("Download Completed")
    else:
        print("Already base git repo exists")


def fetch():
    csv_df = pd.read_csv(CSV, delimiter=';')
    csv_df = csv_df[csv_df['security'] == 1]
    csv_df.drop_duplicates(['link', 'date'], inplace=True)
    if csv_df.shape[0]:
        print("Totally {} commit system found".format(csv_df.shape[0]))
        save_repo()
    r = g.get_repo(f"{USERNAME}/{REPO}")
    for index, row in csv_df.iterrows():
        try:
            issue_id = row['link'].split('/')[-1]
            check_remaining_calls()
            issue = r.get_issue(number=int(issue_id))
            for commit in r.get_commits(until=issue.created_at).reversed:
                if commit.commit.committer.date < issue.created_at:
                    fetch_from_git(commit.sha)
                    break
        except Exception as e:
            print(e)
    shutil.rmtree('{}'.format(REPO))


def fetch_from_git(sha):
    if os.path.exists("{}_{}".format(REPO, sha)) or os.path.exists("{}_{}.udb".format(REPO, sha)):
        print("Code base already exists for this commit: {}".format(sha))
    else:
        print("Copying and resetting to Commit: {}".format(sha))
        src = '{}'.format(REPO)
        des_path = '{}_{}'.format(REPO, sha)
        shutil.copytree(src, des_path)
        repo = git.Repo(os.path.join(des_path))
        repo.git.reset(sha)
        print("Completed")
    run_metrics(sha)


def run_metrics(sha):
    os_path = os.environ['PATH']
    os.environ['PATH'] = TOOL_LINK
    my_env = os.environ.copy()
    if not os.path.exists("{}_{}.csv".format(REPO, sha)):
        repo_name = "{}_{}".format(REPO, sha)
        print("Processing Metrics calculation for {}".format(repo_name))
        db_name = "{}_{}.udb".format(REPO, sha)
        cmd = "und create -db {} -languages all add {}".format(db_name, repo_name)
        subprocess.call(cmd.split(), env=my_env)
        cmd = "und -db {} analyze > /dev/null 2>&1".format(db_name)
        subprocess.call(cmd.split(), env=my_env)
        print("Generating Metrics CSV for {}".format(repo_name))
        cmd = "und -db {} settings -metrics all".format(db_name)
        subprocess.call(cmd.split(), env=my_env)
        cmd = "und -db {} metrics".format(db_name)
        subprocess.call(cmd.split(), env=my_env)
        os.remove(db_name)
        shutil.rmtree(repo_name)
        print("Completed CSV generation for {}".format(repo_name))
    else:
        print("CSV already exists for this commit")
    os.environ['PATH'] = os_path


if __name__ == '__main__':
    fetch()

