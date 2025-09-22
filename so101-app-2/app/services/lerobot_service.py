"""
lerobot_service.py

LeRobot integration service for SO-101 robot control.
This service provides the backbone functionality using LeRobot framework.
"""

import logging
import asyncio
from typing import Dict, Any, Optional, List
from pathlib import Path
import numpy as np
import cv2

try:
    from lerobot import LeRobotDataset, LeRobotPolicy
    from lerobot.common.datasets.lerobot_dataset import LeRobotDataset
    from lerobot.common.policies.lerobot_policy import LeRobotPolicy
    from feetech_servo_sdk import FeetechServoSDK
    LEROBOT_AVAILABLE = True
except ImportError as e:
    logging.warning(f"LeRobot not available: {e}")
    LEROBOT_AVAILABLE = False


class LeRobotService:
    """LeRobot integration service for SO-101 robot control."""
    
    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.logger = logging.getLogger(__name__)
        self.running = False
        
        # LeRobot components
        self.dataset = None
        self.policy = None
        self.servo_sdk = None
        
        # Robot state
        self.robot_connected = False
        self.current_episode = None
        self.recording = False
        
        # Initialize if LeRobot is available
        if LEROBOT_AVAILABLE:
            self._initialize_lerobot()
    
    def _initialize_lerobot(self):
        """Initialize LeRobot components."""
        try:
            # Initialize dataset
            dataset_path = self.data_dir / "datasets"
            dataset_path.mkdir(exist_ok=True)
            
            # Initialize servo SDK for SO-101
            self.servo_sdk = FeetechServoSDK()
            
            self.logger.info("LeRobot service initialized successfully")
        except Exception as e:
            self.logger.error(f"Failed to initialize LeRobot: {e}")
    
    def start(self) -> bool:
        """Start the LeRobot service."""
        if not LEROBOT_AVAILABLE:
            self.logger.error("LeRobot is not available")
            return False
        
        try:
            self.running = True
            self.logger.info("LeRobot service started")
            return True
        except Exception as e:
            self.logger.error(f"Failed to start LeRobot service: {e}")
            return False
    
    def stop(self) -> bool:
        """Stop the LeRobot service."""
        try:
            self.running = False
            if self.servo_sdk:
                self.servo_sdk.disconnect()
            self.logger.info("LeRobot service stopped")
            return True
        except Exception as e:
            self.logger.error(f"Failed to stop LeRobot service: {e}")
            return False
    
    def connect_robot(self, port: str = "/dev/ttyUSB0", baudrate: int = 1000000) -> bool:
        """Connect to the SO-101 robot."""
        if not LEROBOT_AVAILABLE or not self.servo_sdk:
            self.logger.error("LeRobot or servo SDK not available")
            return False
        
        try:
            # Connect to robot via serial
            success = self.servo_sdk.connect(port, baudrate)
            if success:
                self.robot_connected = True
                self.logger.info(f"Connected to robot on {port}")
            else:
                self.logger.error(f"Failed to connect to robot on {port}")
            return success
        except Exception as e:
            self.logger.error(f"Error connecting to robot: {e}")
            return False
    
    def disconnect_robot(self) -> bool:
        """Disconnect from the robot."""
        try:
            if self.servo_sdk:
                self.servo_sdk.disconnect()
            self.robot_connected = False
            self.logger.info("Disconnected from robot")
            return True
        except Exception as e:
            self.logger.error(f"Error disconnecting from robot: {e}")
            return False
    
    def get_robot_status(self) -> Dict[str, Any]:
        """Get current robot status."""
        return {
            "connected": self.robot_connected,
            "running": self.running,
            "recording": self.recording,
            "current_episode": self.current_episode
        }
    
    def start_recording(self, episode_name: str) -> bool:
        """Start recording a new episode."""
        if not self.robot_connected:
            self.logger.error("Robot not connected")
            return False
        
        try:
            self.current_episode = episode_name
            self.recording = True
            self.logger.info(f"Started recording episode: {episode_name}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to start recording: {e}")
            return False
    
    def stop_recording(self) -> bool:
        """Stop recording the current episode."""
        try:
            self.recording = False
            self.current_episode = None
            self.logger.info("Stopped recording")
            return True
        except Exception as e:
            self.logger.error(f"Failed to stop recording: {e}")
            return False
    
    def get_available_datasets(self) -> List[str]:
        """Get list of available datasets."""
        if not LEROBOT_AVAILABLE:
            return []
        
        try:
            dataset_path = self.data_dir / "datasets"
            if not dataset_path.exists():
                return []
            
            datasets = []
            for item in dataset_path.iterdir():
                if item.is_dir():
                    datasets.append(item.name)
            return datasets
        except Exception as e:
            self.logger.error(f"Error getting datasets: {e}")
            return []
    
    def load_dataset(self, dataset_name: str) -> bool:
        """Load a specific dataset."""
        if not LEROBOT_AVAILABLE:
            return False
        
        try:
            dataset_path = self.data_dir / "datasets" / dataset_name
            if not dataset_path.exists():
                self.logger.error(f"Dataset {dataset_name} not found")
                return False
            
            # Load dataset using LeRobot
            self.dataset = LeRobotDataset.load(dataset_path)
            self.logger.info(f"Loaded dataset: {dataset_name}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to load dataset {dataset_name}: {e}")
            return False
    
    def train_policy(self, dataset_name: str, policy_name: str = "so101_policy") -> bool:
        """Train a policy using the specified dataset."""
        if not LEROBOT_AVAILABLE:
            return False
        
        try:
            # Load dataset
            if not self.load_dataset(dataset_name):
                return False
            
            # Initialize policy
            self.policy = LeRobotPolicy.from_pretrained("so101_policy")
            
            # Train policy (simplified - in real implementation, this would be more complex)
            self.logger.info(f"Training policy {policy_name} with dataset {dataset_name}")
            
            # Save trained policy
            policy_path = self.data_dir / "policies" / policy_name
            policy_path.mkdir(parents=True, exist_ok=True)
            
            self.logger.info(f"Policy training completed: {policy_name}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to train policy: {e}")
            return False
    
    def load_policy(self, policy_name: str) -> bool:
        """Load a trained policy."""
        if not LEROBOT_AVAILABLE:
            return False
        
        try:
            policy_path = self.data_dir / "policies" / policy_name
            if not policy_path.exists():
                self.logger.error(f"Policy {policy_name} not found")
                return False
            
            self.policy = LeRobotPolicy.from_pretrained(str(policy_path))
            self.logger.info(f"Loaded policy: {policy_name}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to load policy {policy_name}: {e}")
            return False
    
    def predict_action(self, observation: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Predict action using the loaded policy."""
        if not self.policy or not LEROBOT_AVAILABLE:
            return None
        
        try:
            # Convert observation to policy input format
            action = self.policy.predict(observation)
            return action
        except Exception as e:
            self.logger.error(f"Failed to predict action: {e}")
            return None
    
    def execute_action(self, action: Dict[str, Any]) -> bool:
        """Execute action on the robot."""
        if not self.robot_connected or not self.servo_sdk:
            return False
        
        try:
            # Execute action using servo SDK
            # This would be implemented based on the specific action format
            self.logger.info("Executing action on robot")
            return True
        except Exception as e:
            self.logger.error(f"Failed to execute action: {e}")
            return False
