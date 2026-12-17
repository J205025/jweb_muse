# backend/cron_task.py
import sys
import os

# Add the project's backend directory to the Python path
# This is necessary so that the script can find the 'my_package' module
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.append(project_root)

from my_package.mpd_controller import MPDClientController
from twstockobvstate_task import update_observe_stocks

def play_playlist():
    """
    Connects to MPD, loads the '定期播放' playlist, and starts playback.
    """
    print("Executing cron task: play_playlist")
    mpd_controller = MPDClientController()
    mpd_controller.connect()

    if not mpd_controller.is_connected:
        print("Cron task failed: Could not connect to MPD.")
        return

    try:
        print("Setting random and repeat modes.")
        mpd_controller.random(1)
        mpd_controller.repeat(1)
        print("Clearing current queue.")
        mpd_controller.queue_clearsongs()
        print("Loading playlist: 定期播放")
        mpd_controller.queue_loadfrom_playlist("定期播放")
        print("Starting playback.")
        mpd_controller.play()
        print("Cron task completed successfully.")
    except Exception as e:
        print(f"An error occurred during the cron task: {e}")
    finally:
        mpd_controller.disconnect()
        print("Disconnected from MPD.")

def run_twstock_task():
    """
    Runs the TWSE data fetching task.
    """
    print("Executing cron task: run_twstock_task")
    try:
        fetch_and_store_twse_data()
        print("Cron task completed successfully.")
    except Exception as e:
        print(f"An error occurred during the cron task: {e}")

def run_obvstock_task():
    """
    Runs the observation stock update task.
    """
    print("Executing cron task: run_obvstock_task")
    try:
        update_observe_stocks()
        print("Cron task completed successfully.")
    except Exception as e:
        print(f"An error occurred during the cron task: {e}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        task_name = sys.argv[1]
        if task_name == "play_playlist":
            play_playlist()
        elif task_name == "twstock":
            run_twstock_task()
        elif task_name == "obvstock":
            run_obvstock_task()
        else:
            print(f"Unknown task: {task_name}")
    else:
        play_playlist()
