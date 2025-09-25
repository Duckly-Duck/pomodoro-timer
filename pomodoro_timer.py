#!/usr/bin/env python3
"""
Pomodoro Timer Application
A comprehensive timer with customizable settings, pause/resume, timestamps, and session tracking.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import time
import threading
import json
import os
from datetime import datetime, timedelta
import winsound  # For Windows sound notifications

class PomodoroTimer:
    def __init__(self, root):
        self.root = root
        self.root.title("Pomodoro Timer")
        self.root.geometry("500x700")
        self.root.resizable(False, False)
        
        # Timer state variables
        self.is_running = False
        self.is_paused = False
        self.current_phase = "work"  # "work", "short_break", "long_break"
        self.time_remaining = 0
        self.session_count = 0
        self.completed_sessions = 0
        
        # Default settings (in minutes)
        self.work_duration = 25
        self.short_break_duration = 5
        self.long_break_duration = 15
        self.sessions_before_long_break = 4
        
        # Session tracking
        self.session_history = []
        self.current_session_start = None
        self.total_work_time = 0
        self.total_break_time = 0
        
        # Load settings and history
        self.load_data()
        
        # Setup GUI
        self.setup_gui()
        
        # Initialize timer display
        self.update_display()
        
        # Auto-save data every 30 seconds
        self.auto_save()
    
    def setup_gui(self):
        """Create the GUI interface"""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        title_label = ttk.Label(main_frame, text="🍅 Pomodoro Timer", 
                               font=("Arial", 20, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Current phase indicator
        self.phase_label = ttk.Label(main_frame, text="Ready to start", 
                                    font=("Arial", 14))
        self.phase_label.grid(row=1, column=0, columnspan=2, pady=(0, 10))
        
        # Timer display
        self.time_label = ttk.Label(main_frame, text="25:00", 
                                   font=("Arial", 36, "bold"))
        self.time_label.grid(row=2, column=0, columnspan=2, pady=(0, 20))
        
        # Progress bar
        self.progress = ttk.Progressbar(main_frame, length=300, mode='determinate')
        self.progress.grid(row=3, column=0, columnspan=2, pady=(0, 20))
        
        # Control buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=4, column=0, columnspan=2, pady=(0, 20))
        
        self.start_pause_btn = ttk.Button(button_frame, text="Start", 
                                         command=self.toggle_timer, width=12)
        self.start_pause_btn.grid(row=0, column=0, padx=5)
        
        self.reset_btn = ttk.Button(button_frame, text="Reset", 
                                   command=self.reset_timer, width=12)
        self.reset_btn.grid(row=0, column=1, padx=5)
        
        self.skip_btn = ttk.Button(button_frame, text="Skip Phase", 
                                  command=self.skip_phase, width=12)
        self.skip_btn.grid(row=0, column=2, padx=5)
        
        # Settings frame
        settings_frame = ttk.LabelFrame(main_frame, text="Settings", padding="10")
        settings_frame.grid(row=5, column=0, columnspan=2, pady=(0, 20), sticky=(tk.W, tk.E))
        
        # Work duration
        ttk.Label(settings_frame, text="Work Duration (min):").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.work_var = tk.StringVar(value=str(self.work_duration))
        work_entry = ttk.Entry(settings_frame, textvariable=self.work_var, width=10)
        work_entry.grid(row=0, column=1, sticky=tk.W, padx=(10, 0), pady=2)
        
        # Short break duration
        ttk.Label(settings_frame, text="Short Break (min):").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.short_break_var = tk.StringVar(value=str(self.short_break_duration))
        short_break_entry = ttk.Entry(settings_frame, textvariable=self.short_break_var, width=10)
        short_break_entry.grid(row=1, column=1, sticky=tk.W, padx=(10, 0), pady=2)
        
        # Long break duration
        ttk.Label(settings_frame, text="Long Break (min):").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.long_break_var = tk.StringVar(value=str(self.long_break_duration))
        long_break_entry = ttk.Entry(settings_frame, textvariable=self.long_break_var, width=10)
        long_break_entry.grid(row=2, column=1, sticky=tk.W, padx=(10, 0), pady=2)
        
        # Sessions before long break
        ttk.Label(settings_frame, text="Sessions before long break:").grid(row=3, column=0, sticky=tk.W, pady=2)
        self.sessions_var = tk.StringVar(value=str(self.sessions_before_long_break))
        sessions_entry = ttk.Entry(settings_frame, textvariable=self.sessions_var, width=10)
        sessions_entry.grid(row=3, column=1, sticky=tk.W, padx=(10, 0), pady=2)
        
        # Apply settings button
        apply_btn = ttk.Button(settings_frame, text="Apply Settings", 
                              command=self.apply_settings)
        apply_btn.grid(row=4, column=0, columnspan=2, pady=(10, 0))
        
        # Statistics frame
        stats_frame = ttk.LabelFrame(main_frame, text="Statistics", padding="10")
        stats_frame.grid(row=6, column=0, columnspan=2, pady=(0, 20), sticky=(tk.W, tk.E))
        
        self.stats_label = ttk.Label(stats_frame, text="", justify=tk.LEFT)
        self.stats_label.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        # Session history button
        history_btn = ttk.Button(main_frame, text="View Session History", 
                                command=self.show_history)
        history_btn.grid(row=7, column=0, columnspan=2)
        
        self.update_stats_display()
    
    def apply_settings(self):
        """Apply user settings"""
        try:
            new_work = int(self.work_var.get())
            new_short_break = int(self.short_break_var.get())
            new_long_break = int(self.long_break_var.get())
            new_sessions = int(self.sessions_var.get())
            
            if all(val > 0 for val in [new_work, new_short_break, new_long_break, new_sessions]):
                self.work_duration = new_work
                self.short_break_duration = new_short_break
                self.long_break_duration = new_long_break
                self.sessions_before_long_break = new_sessions
                
                # Reset timer if not running
                if not self.is_running:
                    self.reset_timer()
                
                messagebox.showinfo("Settings", "Settings applied successfully!")
                self.save_data()
            else:
                messagebox.showerror("Error", "All values must be positive integers!")
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numbers!")
    
    def toggle_timer(self):
        """Start, pause, or resume the timer"""
        if not self.is_running and not self.is_paused:
            # Starting fresh
            self.start_timer()
        elif self.is_running and not self.is_paused:
            # Pause
            self.pause_timer()
        elif self.is_paused:
            # Resume
            self.resume_timer()
    
    def start_timer(self):
        """Start the timer"""
        self.is_running = True
        self.is_paused = False
        self.current_session_start = datetime.now()
        
        # Set initial time if not already set
        if self.time_remaining == 0:
            if self.current_phase == "work":
                self.time_remaining = self.work_duration * 60
            elif self.current_phase == "short_break":
                self.time_remaining = self.short_break_duration * 60
            elif self.current_phase == "long_break":
                self.time_remaining = self.long_break_duration * 60
        
        self.start_pause_btn.config(text="Pause")
        self.update_phase_display()
        
        # Start timer thread
        self.timer_thread = threading.Thread(target=self.timer_loop, daemon=True)
        self.timer_thread.start()
    
    def pause_timer(self):
        """Pause the timer"""
        self.is_paused = True
        self.start_pause_btn.config(text="Resume")
        self.phase_label.config(text=f"Paused - {self.get_phase_name()}")
    
    def resume_timer(self):
        """Resume the timer"""
        self.is_paused = False
        self.start_pause_btn.config(text="Pause")
        self.update_phase_display()
    
    def reset_timer(self):
        """Reset the timer to initial state"""
        self.is_running = False
        self.is_paused = False
        self.current_phase = "work"
        self.time_remaining = 0
        
        self.start_pause_btn.config(text="Start")
        self.phase_label.config(text="Ready to start")
        self.update_display()
        self.progress['value'] = 0
    
    def skip_phase(self):
        """Skip to the next phase"""
        if self.is_running or self.is_paused:
            self.complete_phase()
    
    def timer_loop(self):
        """Main timer loop"""
        while self.is_running:
            if not self.is_paused:
                if self.time_remaining > 0:
                    time.sleep(1)
                    self.time_remaining -= 1
                    self.root.after(0, self.update_display)
                else:
                    # Phase completed
                    self.root.after(0, self.complete_phase)
                    break
            else:
                time.sleep(0.1)
    
    def complete_phase(self):
        """Complete the current phase and move to next"""
        # Log the completed session
        end_time = datetime.now()
        duration = self.get_current_phase_duration()
        
        session_data = {
            "phase": self.current_phase,
            "start_time": self.current_session_start.isoformat() if self.current_session_start else None,
            "end_time": end_time.isoformat(),
            "duration_minutes": duration,
            "completed": True
        }
        
        self.session_history.append(session_data)
        
        # Update statistics
        if self.current_phase == "work":
            self.total_work_time += duration
            self.completed_sessions += 1
        else:
            self.total_break_time += duration
        
        # Play notification sound
        self.play_notification()
        
        # Move to next phase
        if self.current_phase == "work":
            self.session_count += 1
            if self.session_count % self.sessions_before_long_break == 0:
                self.current_phase = "long_break"
            else:
                self.current_phase = "short_break"
        else:
            self.current_phase = "work"
        
        # Reset timer for next phase
        self.is_running = False
        self.is_paused = False
        self.time_remaining = 0
        self.start_pause_btn.config(text="Start")
        
        # Show completion message
        phase_name = session_data["phase"].replace("_", " ").title()
        next_phase = self.get_phase_name()
        messagebox.showinfo("Phase Complete!", 
                           f"{phase_name} completed!\nNext: {next_phase}")
        
        self.update_display()
        self.update_stats_display()
        self.save_data()
    
    def get_current_phase_duration(self):
        """Get the duration of the current phase in minutes"""
        if self.current_phase == "work":
            return self.work_duration
        elif self.current_phase == "short_break":
            return self.short_break_duration
        elif self.current_phase == "long_break":
            return self.long_break_duration
        return 0
    
    def get_phase_name(self):
        """Get human-readable phase name"""
        phase_names = {
            "work": "Work Session",
            "short_break": "Short Break",
            "long_break": "Long Break"
        }
        return phase_names.get(self.current_phase, "Unknown")
    
    def update_phase_display(self):
        """Update the phase display"""
        phase_name = self.get_phase_name()
        if self.is_running:
            self.phase_label.config(text=f"Active: {phase_name}")
        else:
            self.phase_label.config(text=f"Ready: {phase_name}")
    
    def update_display(self):
        """Update the timer display"""
        if self.time_remaining == 0 and not self.is_running:
            # Set time for current phase
            if self.current_phase == "work":
                self.time_remaining = self.work_duration * 60
            elif self.current_phase == "short_break":
                self.time_remaining = self.short_break_duration * 60
            elif self.current_phase == "long_break":
                self.time_remaining = self.long_break_duration * 60
        
        # Format time display
        minutes = self.time_remaining // 60
        seconds = self.time_remaining % 60
        time_text = f"{minutes:02d}:{seconds:02d}"
        self.time_label.config(text=time_text)
        
        # Update progress bar
        total_duration = self.get_current_phase_duration() * 60
        if total_duration > 0:
            progress_value = ((total_duration - self.time_remaining) / total_duration) * 100
            self.progress['value'] = progress_value
        
        # Update window title
        if self.is_running and not self.is_paused:
            self.root.title(f"🍅 {time_text} - {self.get_phase_name()}")
        else:
            self.root.title("🍅 Pomodoro Timer")
        
        self.update_phase_display()
    
    def update_stats_display(self):
        """Update statistics display"""
        total_sessions = len([s for s in self.session_history if s["phase"] == "work"])
        today_sessions = len([s for s in self.session_history 
                            if s["phase"] == "work" and 
                            datetime.fromisoformat(s["end_time"]).date() == datetime.now().date()])
        
        stats_text = f"""Session #{self.session_count + 1} | Completed: {self.completed_sessions}
Today: {today_sessions} sessions | Total: {total_sessions} sessions
Work Time: {self.total_work_time} min | Break Time: {self.total_break_time} min"""
        
        self.stats_label.config(text=stats_text)
    
    def play_notification(self):
        """Play notification sound"""
        try:
            # Simple beep sound for Windows
            winsound.Beep(800, 1000)  # 800 Hz for 1 second
        except:
            # Fallback if winsound fails
            print("\a")  # System bell
    
    def show_history(self):
        """Show session history in a new window"""
        history_window = tk.Toplevel(self.root)
        history_window.title("Session History")
        history_window.geometry("600x400")
        
        # Create text widget with scrollbar
        text_frame = ttk.Frame(history_window)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        scrollbar = ttk.Scrollbar(text_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        text_widget = tk.Text(text_frame, yscrollcommand=scrollbar.set, wrap=tk.WORD)
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=text_widget.yview)
        
        # Add history content
        if not self.session_history:
            text_widget.insert(tk.END, "No session history yet.")
        else:
            text_widget.insert(tk.END, "SESSION HISTORY\n" + "="*50 + "\n\n")
            
            for i, session in enumerate(reversed(self.session_history), 1):
                start_time = datetime.fromisoformat(session["start_time"]) if session["start_time"] else None
                end_time = datetime.fromisoformat(session["end_time"])
                
                phase_name = session["phase"].replace("_", " ").title()
                
                text_widget.insert(tk.END, f"{i}. {phase_name}\n")
                if start_time:
                    text_widget.insert(tk.END, f"   Started: {start_time.strftime('%Y-%m-%d %H:%M:%S')}\n")
                text_widget.insert(tk.END, f"   Ended: {end_time.strftime('%Y-%m-%d %H:%M:%S')}\n")
                text_widget.insert(tk.END, f"   Duration: {session['duration_minutes']} minutes\n")
                text_widget.insert(tk.END, f"   Status: {'Completed' if session['completed'] else 'Interrupted'}\n\n")
        
        text_widget.config(state=tk.DISABLED)
    
    def save_data(self):
        """Save settings and session data"""
        data = {
            "settings": {
                "work_duration": self.work_duration,
                "short_break_duration": self.short_break_duration,
                "long_break_duration": self.long_break_duration,
                "sessions_before_long_break": self.sessions_before_long_break
            },
            "stats": {
                "completed_sessions": self.completed_sessions,
                "total_work_time": self.total_work_time,
                "total_break_time": self.total_break_time
            },
            "session_history": self.session_history
        }
        
        try:
            with open("pomodoro_data.json", "w") as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving data: {e}")
    
    def load_data(self):
        """Load settings and session data"""
        try:
            if os.path.exists("pomodoro_data.json"):
                with open("pomodoro_data.json", "r") as f:
                    data = json.load(f)
                
                # Load settings
                settings = data.get("settings", {})
                self.work_duration = settings.get("work_duration", 25)
                self.short_break_duration = settings.get("short_break_duration", 5)
                self.long_break_duration = settings.get("long_break_duration", 15)
                self.sessions_before_long_break = settings.get("sessions_before_long_break", 4)
                
                # Load stats
                stats = data.get("stats", {})
                self.completed_sessions = stats.get("completed_sessions", 0)
                self.total_work_time = stats.get("total_work_time", 0)
                self.total_break_time = stats.get("total_break_time", 0)
                
                # Load session history
                self.session_history = data.get("session_history", [])
        except Exception as e:
            print(f"Error loading data: {e}")
    
    def auto_save(self):
        """Auto-save data every 30 seconds"""
        self.save_data()
        self.root.after(30000, self.auto_save)  # 30 seconds
    
    def on_closing(self):
        """Handle window closing"""
        self.save_data()
        self.root.destroy()

def main():
    """Main function to run the application"""
    root = tk.Tk()
    app = PomodoroTimer(root)
    
    # Handle window closing
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    
    # Start the GUI
    root.mainloop()

if __name__ == "__main__":
    main()