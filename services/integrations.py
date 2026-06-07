import aiohttp
import requests
from typing import Optional, List, Dict
from core.config import get_settings

settings = get_settings()


class NutritionAPIClient:
    """Client for USDA FoodData Central API"""
    
    BASE_URL = "https://fdc.nal.usda.gov/api/v1"
    
    @staticmethod
    def search_foods(query: str, limit: int = 10) -> List[Dict]:
        """
        Search for foods using USDA FoodData Central API
        """
        if not settings.usda_api_key:
            return []
        
        try:
            url = f"{NutritionAPIClient.BASE_URL}/foods/search"
            params = {
                "query": query,
                "pageSize": limit,
                "api_key": settings.usda_api_key
            }
            
            response = requests.get(url, params=params, timeout=5)
            response.raise_for_status()
            data = response.json()
            
            foods = []
            for food in data.get("foods", []):
                foods.append({
                    "fdc_id": food.get("fdcId"),
                    "name": food.get("description"),
                    "calories": get_food_calories(food),
                    "brand_owner": food.get("brandOwner")
                })
            
            return foods
        except Exception as e:
            print(f"Error searching foods: {e}")
            return []
    
    @staticmethod
    def get_food_nutrients(fdc_id: str) -> Dict:
        """
        Get detailed nutrient information for a food
        """
        if not settings.usda_api_key:
            return {}
        
        try:
            url = f"{NutritionAPIClient.BASE_URL}/food/{fdc_id}"
            params = {"api_key": settings.usda_api_key}
            
            response = requests.get(url, params=params, timeout=5)
            response.raise_for_status()
            data = response.json()
            
            nutrients = {}
            for nutrient in data.get("foodNutrients", []):
                nutrient_name = nutrient.get("nutrient", {}).get("name", "").lower()
                if "energy" in nutrient_name:
                    nutrients["calories"] = nutrient.get("value", 0)
                elif "protein" in nutrient_name:
                    nutrients["protein"] = nutrient.get("value", 0)
                elif "carbohydrate" in nutrient_name:
                    nutrients["carbs"] = nutrient.get("value", 0)
                elif "lipid" in nutrient_name and "total" in nutrient_name:
                    nutrients["fat"] = nutrient.get("value", 0)
            
            return nutrients
        except Exception as e:
            print(f"Error getting food nutrients: {e}")
            return {}


class ExerciseAPIClient:
    """Client for Wger API (exercise database)"""
    
    BASE_URL = "https://wger.de/api/v2"
    
    @staticmethod
    def search_exercises(query: str, limit: int = 10) -> List[Dict]:
        """
        Search for exercises using Wger API
        """
        try:
            url = f"{ExerciseAPIClient.BASE_URL}/exercise/"
            params = {
                "search": query,
                "limit": limit,
                "format": "json"
            }
            
            response = requests.get(url, params=params, timeout=5)
            response.raise_for_status()
            data = response.json()
            
            exercises = []
            for exercise in data.get("results", []):
                exercises.append({
                    "id": exercise.get("id"),
                    "name": exercise.get("name"),
                    "description": exercise.get("description"),
                    "category": exercise.get("category"),
                    "muscles": exercise.get("muscles")
                })
            
            return exercises
        except Exception as e:
            print(f"Error searching exercises: {e}")
            return []


class HealthDataClient:
    """Client for health data integrations (Apple HealthKit, Google Fit, Firebase)"""
    
    @staticmethod
    def validate_firebase_token(token: str) -> Optional[Dict]:
        """
        Validate Firebase ID token
        Note: This is a placeholder. In production, use Firebase Admin SDK.
        """
        try:
            # In production, use firebase_admin.auth.verify_id_token()
            # This is a simplified example
            return {"uid": "user_123", "email": "user@example.com"}
        except Exception as e:
            print(f"Error validating token: {e}")
            return None
    
    @staticmethod
    async def sync_google_fit_data(access_token: str) -> Optional[Dict]:
        """
        Sync data from Google Fit API
        Note: This is a placeholder for demonstration.
        """
        try:
            async with aiohttp.ClientSession() as session:
                headers = {"Authorization": f"Bearer {access_token}"}
                url = "https://www.googleapis.com/fitness/v1/users/me/dataset:aggregate"
                
                # This would be implemented with actual Google Fit API calls
                return None
        except Exception as e:
            print(f"Error syncing Google Fit data: {e}")
            return None
    
    @staticmethod
    async def sync_apple_health_data(health_kit_token: str) -> Optional[Dict]:
        """
        Sync data from Apple HealthKit
        Note: This requires HealthKit framework on iOS/macOS.
        """
        try:
            # This would be implemented in the mobile app
            # Backend receives processed data from the app
            return None
        except Exception as e:
            print(f"Error syncing Apple Health data: {e}")
            return None


def get_food_calories(food_data: Dict) -> float:
    """Extract calories from USDA food data"""
    try:
        for nutrient in food_data.get("foodNutrients", []):
            if nutrient.get("nutrientCode") == "208":  # Energy (kcal)
                return nutrient.get("value", 0)
    except:
        pass
    return 0
