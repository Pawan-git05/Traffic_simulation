"""
Synchronization manager for handling mutual exclusion and deadlock prevention.
Implements semaphores and mutexes to control access to the intersection.
"""

import threading
import time
from enum import Enum

class LockState(Enum):
    """States of a lock/semaphore."""
    FREE = "free"
    LOCKED = "locked"

class SynchronizationManager:
    """Manages synchronization primitives for the traffic simulation."""
    
    def __init__(self):
        # Mutex for intersection access
        self.intersection_mutex = threading.Lock()
        self.intersection_locked = False
        self.locked_by = None
        
        # Semaphores for each direction
        self.direction_semaphores = {
            'north': threading.Semaphore(1),
            'south': threading.Semaphore(1),
            'east': threading.Semaphore(1),
            'west': threading.Semaphore(1)
        }
        
        # Deadlock detection
        self.deadlock_detected = False
        self.last_activity_time = time.time()
        self.activity_timeout = 5.0  # seconds
        
        # Statistics
        self.lock_contention_count = 0
        self.deadlock_resolution_count = 0
    
    def acquire_intersection(self, direction):
        """Acquire exclusive access to the intersection."""
        try:
            # Try to acquire the intersection mutex
            if self.intersection_mutex.acquire(blocking=False):
                self.intersection_locked = True
                self.locked_by = direction
                return True
            else:
                self.lock_contention_count += 1
                return False
        except Exception as e:
            print(f"Error acquiring intersection: {e}")
            return False
    
    def release_intersection(self, direction):
        """Release exclusive access to the intersection."""
        if self.intersection_locked and self.locked_by == direction:
            self.intersection_mutex.release()
            self.intersection_locked = False
            self.locked_by = None
            self.last_activity_time = time.time()
            return True
        return False
    
    def is_intersection_available(self):
        """Check if intersection is available."""
        return not self.intersection_locked
    
    def get_locked_direction(self):
        """Get the direction that currently has the intersection locked."""
        return self.locked_by
    
    def check_for_deadlock(self, lanes):
        """Check for potential deadlock situations."""
        current_time = time.time()
        
        # Check if all lanes have vehicles waiting
        all_lanes_busy = all(len(lane.vehicles) > 0 for lane in lanes.values())
        
        # Check if no activity for too long
        no_activity = (current_time - self.last_activity_time) > self.activity_timeout
        
        # Check if intersection is locked but no movement
        intersection_stuck = (self.intersection_locked and 
                            all_lanes_busy and 
                            no_activity)
        
        if intersection_stuck:
            self.deadlock_detected = True
            self._resolve_deadlock()
            return True
        
        return False
    
    def _resolve_deadlock(self):
        """Resolve deadlock by forcing release of intersection."""
        if self.intersection_locked:
            print("Deadlock detected! Forcing intersection release...")
            self.intersection_mutex.release()
            self.intersection_locked = False
            self.locked_by = None
            self.deadlock_resolution_count += 1
            self.last_activity_time = time.time()
            self.deadlock_detected = False
    
    def get_statistics(self):
        """Get synchronization statistics."""
        return {
            'lock_contention_count': self.lock_contention_count,
            'deadlock_resolution_count': self.deadlock_resolution_count,
            'intersection_locked': self.intersection_locked,
            'locked_by': self.locked_by,
            'deadlock_detected': self.deadlock_detected
        }
    
    def reset_statistics(self):
        """Reset synchronization statistics."""
        self.lock_contention_count = 0
        self.deadlock_resolution_count = 0
        self.deadlock_detected = False
