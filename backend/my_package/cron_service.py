# my_package/cron_service.py
import os
from crontab import CronTab
from .mpd_controller import MPDClientController
from typing import Optional, List

backend_dir = os.path.dirname(os.path.dirname(__file__))
python_executable = os.path.join(backend_dir, ".venv/bin/python")

TASKS = {
    "cron_podcast_channels_task.py": {
        "comment": "engPodcastpage-cron",
        "command": f"cd {backend_dir} && {python_executable} cron_podcast_channels_task.py >> cron_podcast_channels_task.log 2>&1"
    },
    "cron_mpd_task.py": {
        "comment": "mpd-player-cron",
        "command": f"{python_executable} {os.path.join(backend_dir, 'cron_mpd_task.py')}"
    },
    "cron_twstockjsonlist1.py": {
        "comment": "twstockjsonlist1-cron",
        "command": f"cd {backend_dir} && {python_executable} cron_twstockjsonlist1.py >> cron_twstockjsonlist1.log 2>&1"
    },
    "cron_twstockjsonlist2.py": {
        "comment": "twstockjsonlist2-cron",
        "command": f"cd {backend_dir} && {python_executable} cron_twstockjsonlist2.py >> cron_twstockjsonlist2.log 2>&1"
    },
    "cron_twstocktrandata.py": {
        "comment": "twstocktrandata-cron",
        "command": f"cd {backend_dir} && {python_executable} cron_twstocktrandata.py >> cron_twstocktrandata.log 2>&1"
    },
    "cron_twstock_sync_db.py": {
        "comment": "twstocksyncdb-cron",
        "command": f"cd {backend_dir} && {python_executable} cron_twstock_sync_db.py >> cron_twstock_sync_db.log 2>&1"
    },
    "cron_twstocktrandata_predict.py": {
        "comment": "twstockpredict-cron",
        "command": f"cd {backend_dir} && {python_executable} cron_twstocktrandata_predict.py >> cron_twstockpredict.log 2>&1"
    }
}

def run_cron_job_now(task_name: str):
    """
    Runs the cron job immediately as a subprocess.
    """
    if task_name not in TASKS:
        raise Exception(f"Task {task_name} is not supported.")
    
    command = TASKS[task_name]["command"]
    import subprocess
    subprocess.Popen(command, shell=True)
    return {"message": f"Task '{task_name}' started."}


def get_cron_jobs(task_name: Optional[str] = None):
    """
    Lists cron jobs managed by this application.
    """
    cron = CronTab(user=True)
    jobs = []
    
    target_comments = [TASKS[task_name]["comment"]] if task_name and task_name in TASKS else [t["comment"] for t in TASKS.values()]
    
    for job in cron:
        if job.comment in target_comments:
            schedule_parts = [
                str(job.minute),
                str(job.hour),
                str(job.dom),
                str(job.month),
                str(job.dow)
            ]
            
            job_task_name = "unknown"
            for t_name, t_info in TASKS.items():
                if t_info["comment"] == job.comment:
                    job_task_name = t_name
                    break

            jobs.append({
                "task_name": job_task_name,
                "schedule": ' '.join(schedule_parts),
                "command": job.command,
                "comment": job.comment
            })
    return jobs

def add_cron_job(task_name: str, hour: int, minute: int, day_of_week: Optional[List[int]] = None):
    """
    Adds a new cron job for the given task.
    """
    if task_name not in TASKS:
        raise Exception(f"Task {task_name} is not supported.")
        
    cron = CronTab(user=True)
    
    # Specific setup for mpd task
    if task_name == "cron_mpd_task.py":
        mpd_controller = MPDClientController()
        mpd_controller.connect()
        if mpd_controller.is_connected:
            mpd_controller.create_playlist_if_not_exists("定期播放", "定期播放")
            mpd_controller.disconnect()
        else:
            raise Exception("MPD is not connected.")

    task_info = TASKS[task_name]
    command = task_info["command"]
    comment = task_info["comment"]
    
    # Remove existing job for this task to avoid duplicates
    remove_cron_job(task_name)
    
    # Determine day of week setting
    if day_of_week is None or len(day_of_week) == 0 or len(day_of_week) == 7:
        dow_cron_value = '*' # Every day
    else:
        dow_cron_value = ','.join(map(str, sorted(day_of_week))) # Specific days

    job = cron.new(command=command, comment=comment)
    cron_schedule = f"{minute} {hour} * * {dow_cron_value}"
    job.setall(cron_schedule)
    cron.write()
    return {"message": f"Cron job '{task_name}' scheduled at {hour:02d}:{minute:02d} on days {dow_cron_value}."}

def remove_cron_job(task_name: str):
    """
    Removes the cron job for the given task.
    """
    if task_name not in TASKS:
        raise Exception(f"Task {task_name} is not supported.")
        
    cron = CronTab(user=True)
    initial_len = len(cron)
    
    target_comment = TASKS[task_name]["comment"]
    
    for job in cron:
        if job.comment == target_comment:
            cron.remove(job)
            
    if len(cron) < initial_len:
        cron.write()
        return {"message": f"Cron job '{task_name}' removed."}
    else:
        return {"message": f"No cron job found to remove for '{task_name}'."}
