# 🍅 Pomodoro Timer Application

A comprehensive Pomodoro timer built with Python and tkinter, featuring customizable settings, session tracking, and advanced productivity features.

## Features

### Core Timer Functionality
- **Work/Break Cycles**: Automatic switching between work sessions and breaks
- **Customizable Durations**: Set your own work time, short break, and long break durations
- **Visual Progress**: Progress bar and large countdown display
- **Audio Notifications**: Sound alerts when phases complete

### Control Features
- **Start/Pause/Resume**: Full control over timer state
- **Reset Timer**: Start over at any time
- **Skip Phase**: Jump to the next phase when needed
- **Phase Indicators**: Clear display of current phase (work, short break, long break)

### Advanced Features
- **Session Tracking**: Complete history of all completed sessions
- **Timestamps**: Precise start/end times for each session
- **Statistics**: Track total work time, break time, and session counts
- **Daily Stats**: See today's productivity alongside lifetime totals
- **Persistent Data**: Settings and history saved automatically
- **Window Title Updates**: See remaining time even when minimized

### User Input & Customization
- **Work Duration**: Default 25 minutes (customizable)
- **Short Break**: Default 5 minutes (customizable)
- **Long Break**: Default 15 minutes (customizable)
- **Long Break Frequency**: Default every 4 work sessions (customizable)
- **Real-time Settings**: Apply new settings without restarting

## How to Use

### Getting Started
1. Run the application:
   ```bash
   python pomodoro_timer.py
   ```
   Or double-click `run_pomodoro.bat` on Windows

2. The timer starts ready for a work session (25:00 by default)

### Basic Operation
1. **Start**: Click "Start" to begin a work session
2. **Pause**: Click "Pause" to pause the current session
3. **Resume**: Click "Resume" to continue a paused session
4. **Reset**: Click "Reset" to return to the beginning
5. **Skip Phase**: Click "Skip Phase" to move to the next phase immediately

### Customizing Settings
1. Adjust the time inputs in the Settings section:
   - Work Duration (minutes)
   - Short Break (minutes)
   - Long Break (minutes)
   - Sessions before long break

2. Click "Apply Settings" to save changes

### Viewing Progress
- **Statistics Section**: Shows current session number, completed sessions, today's count, and time totals
- **Session History**: Click "View Session History" to see detailed logs of all sessions
- **Progress Bar**: Visual indicator of current phase progress
- **Window Title**: Shows remaining time when running

## Pomodoro Technique

This timer follows the traditional Pomodoro Technique:

1. **Work Session**: Focus on a single task for the set duration (default 25 minutes)
2. **Short Break**: Take a 5-minute break after each work session
3. **Long Break**: After completing 4 work sessions, take a longer break (15 minutes)
4. **Repeat**: Continue the cycle throughout your work day

## File Structure

- `pomodoro_timer.py` - Main application file
- `run_pomodoro.bat` - Windows batch file for easy launching
- `pomodoro_data.json` - Automatically created to store settings and session history
- `README_Pomodoro.md` - This instruction file

## Technical Details

### Requirements
- Python 3.6+
- tkinter (usually included with Python)
- Windows OS (for sound notifications via winsound)

### Data Storage
The application automatically saves:
- User settings (timer durations, cycle settings)
- Session statistics (completed sessions, total time)
- Complete session history with timestamps

Data is stored in `pomodoro_data.json` and auto-saved every 30 seconds.

### Sound Notifications
- Uses Windows `winsound` module for audio alerts
- Plays a 1-second beep at 800 Hz when phases complete
- Falls back to system bell if winsound unavailable

## Tips for Effective Use

1. **Set Realistic Goals**: Start with default times and adjust based on your attention span
2. **Use Session History**: Review your productivity patterns over time
3. **Minimize Distractions**: Close unnecessary applications during work sessions
4. **Take Real Breaks**: Step away from your computer during break periods
5. **Stay Consistent**: Use the timer regularly to build a productive routine

## Troubleshooting

### Application Won't Start
- Ensure Python 3.6+ is installed
- Check that tkinter is available: `python -c "import tkinter"`

### No Sound Notifications
- The app will still function without sound
- Sound requires Windows environment for `winsound` module

### Data Not Saving
- Check file permissions in the application directory
- Ensure sufficient disk space for `pomodoro_data.json`

## Customization Ideas

The code is well-documented and modular. You can easily:
- Add different notification sounds
- Implement keyboard shortcuts
- Add system tray integration
- Create different timer profiles
- Add task tracking features
- Integrate with other productivity tools

Enjoy your productive Pomodoro sessions! 🍅