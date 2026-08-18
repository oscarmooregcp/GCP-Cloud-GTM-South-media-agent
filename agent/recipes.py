import os
import json
import logging
import re
from typing import List, Dict, Any, Optional

logger = logging.getLogger("recipes")

RECIPES_STORAGE_PATH = os.getenv(
    "RECIPES_STORAGE_PATH",
    os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "recipes.json")
)

SYSTEM_RECIPES: List[Dict[str, Any]] = [
    {
        "id": "carnival-tropical-daylight",
        "name": "Tropical Maritime Daylight",
        "description": "Sony A7R V full-frame, 35mm f/2.8, crisp tropical ocean daylight with punchy brand vibrancy and natural specular water reflections",
        "is_system": True,
        "camera_model": "Sony A7R V",
        "custom_camera_model": "",
        "lens_focal_length": "35mm",
        "custom_focal_length": "",
        "aperture_slider": 3,
        "lighting_style": "bright_airy",
        "lighting_hardness": 35,
        "color_rendition": "color",
        "photographer_style": "",
        "framing_angle": "eye_level",
        "film_grain": "none"
    },
    {
        "id": "carnival-golden-hour-ocean",
        "name": "Sunset Lido Golden Hour",
        "description": "Canon EOS R5, 85mm f/1.2 ultra bokeh, warm golden hour maritime backlighting with Annie Leibovitz style portraiture",
        "is_system": True,
        "camera_model": "Canon EOS R5",
        "custom_camera_model": "",
        "lens_focal_length": "85mm",
        "custom_focal_length": "",
        "aperture_slider": 1,
        "lighting_style": "golden_hour",
        "lighting_hardness": 20,
        "color_rendition": "portra",
        "photographer_style": "Annie Leibovitz (Intimate cinematic portraits)",
        "framing_angle": "three_quarter",
        "film_grain": "subtle"
    },
    {
        "id": "carnival-action-splash",
        "name": "High-Speed Deck Action & Splash",
        "description": "Nikon Z8, 24-70mm f/2.8, high-speed 1/2000s shutter freezing water park splashes, dynamic commercial vibrancy",
        "is_system": True,
        "camera_model": "Nikon Z8",
        "custom_camera_model": "",
        "lens_focal_length": "50mm",
        "custom_focal_length": "",
        "aperture_slider": 4,
        "lighting_style": "bright_airy",
        "lighting_hardness": 50,
        "color_rendition": "color",
        "photographer_style": "Commercial Action & Adventure",
        "framing_angle": "wide_angle",
        "film_grain": "none"
    },
    {
        "id": "carnival-evening-gala",
        "name": "Atrium & Dining Gala Ambiance",
        "description": "Leica SL2, 50mm f/1.4, warm tungsten evening chandelier lighting, rich velvety shadows and champagne gold highlights",
        "is_system": True,
        "camera_model": "Leica SL2",
        "custom_camera_model": "",
        "lens_focal_length": "50mm",
        "custom_focal_length": "",
        "aperture_slider": 2,
        "lighting_style": "rembrandt",
        "lighting_hardness": 65,
        "color_rendition": "cinematic",
        "photographer_style": "Slim Aarons (Effortless glamorous lifestyle)",
        "framing_angle": "three_quarter",
        "film_grain": "subtle"
    },
    {
        "id": "carnival-caribbean-monochrome",
        "name": "Timeless Maritime Monochrome",
        "description": "Leica M11, 35mm f/2.8, dramatic maritime cloudscape and open ocean contrast with Peter Lindbergh emotion",
        "is_system": True,
        "camera_model": "Leica M11",
        "custom_camera_model": "",
        "lens_focal_length": "35mm",
        "custom_focal_length": "",
        "aperture_slider": 3,
        "lighting_style": "soft_diffused",
        "lighting_hardness": 50,
        "color_rendition": "bw",
        "photographer_style": "Peter Lindbergh (Authentic raw emotion & natural skin)",
        "framing_angle": "eye_level",
        "film_grain": "organic"
    }
]

DEFAULT_RECIPE_ID = "carnival-tropical-daylight"


class RecipeManager:
    def __init__(self, storage_path: str = RECIPES_STORAGE_PATH):
        self.storage_path = storage_path
        self._ensure_storage_directory()

    def _ensure_storage_directory(self):
        dir_path = os.path.dirname(self.storage_path)
        if dir_path and not os.path.exists(dir_path):
            try:
                os.makedirs(dir_path, exist_ok=True)
            except Exception as e:
                logger.warning(f"Could not create storage directory {dir_path}: {e}")

    def _slugify(self, text: str) -> str:
        s = re.sub(r"[^\w\s-]", "", text).strip().lower()
        return re.sub(r"[-\s]+", "-", s) or "custom-recipe"

    def load_data(self) -> Dict[str, Any]:
        """Loads recipes and active default from disk, creating default state if missing."""
        if not os.path.exists(self.storage_path):
            initial_data = {
                "default_recipe_id": DEFAULT_RECIPE_ID,
                "custom_recipes": []
            }
            self.save_data(initial_data)
            return {
                "default_recipe_id": DEFAULT_RECIPE_ID,
                "recipes": list(SYSTEM_RECIPES)
            }

        try:
            with open(self.storage_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            default_id = data.get("default_recipe_id", DEFAULT_RECIPE_ID)
            custom_recipes = data.get("custom_recipes", [])

            # Merge system recipes + custom recipes
            combined = list(SYSTEM_RECIPES)
            for cr in custom_recipes:
                cr["is_system"] = False
                combined.append(cr)

            # Ensure valid default_id
            all_ids = {r["id"] for r in combined}
            if default_id not in all_ids:
                default_id = DEFAULT_RECIPE_ID

            return {
                "default_recipe_id": default_id,
                "recipes": combined
            }
        except Exception as e:
            logger.error(f"Error reading recipes storage at {self.storage_path}: {e}")
            return {
                "default_recipe_id": DEFAULT_RECIPE_ID,
                "recipes": list(SYSTEM_RECIPES)
            }

    def save_data(self, data: Dict[str, Any]) -> bool:
        """Writes data to storage file atomically."""
        try:
            self._ensure_storage_directory()
            temp_path = f"{self.storage_path}.tmp"
            with open(temp_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            os.replace(temp_path, self.storage_path)
            return True
        except Exception as e:
            logger.error(f"Error saving recipes storage at {self.storage_path}: {e}")
            return False

    def get_recipes_payload(self) -> Dict[str, Any]:
        """Returns the full dictionary of recipes and current default."""
        return self.load_data()

    def save_recipe(self, recipe_dict: Dict[str, Any], overwrite_id: Optional[str] = None) -> Dict[str, Any]:
        """Saves a new custom recipe or updates an existing custom recipe."""
        data = self.load_data()
        custom_recipes = [r for r in data["recipes"] if not r.get("is_system", False)]
        default_id = data["default_recipe_id"]

        name = recipe_dict.get("name", "").strip() or "Untitled Recipe"
        target_id = overwrite_id

        # If overwriting existing custom recipe
        existing_idx = None
        if target_id:
            for idx, r in enumerate(custom_recipes):
                if r["id"] == target_id:
                    existing_idx = idx
                    break

        if existing_idx is not None:
            # Update existing custom recipe
            updated_recipe = {
                **recipe_dict,
                "id": target_id,
                "name": name,
                "is_system": False
            }
            custom_recipes[existing_idx] = updated_recipe
            saved_id = target_id
        else:
            # Generate new unique id
            base_id = self._slugify(name)
            candidate_id = base_id
            existing_all_ids = {r["id"] for r in SYSTEM_RECIPES} | {r["id"] for r in custom_recipes}
            counter = 1
            while candidate_id in existing_all_ids:
                candidate_id = f"{base_id}-{counter}"
                counter += 1

            new_recipe = {
                **recipe_dict,
                "id": candidate_id,
                "name": name,
                "is_system": False
            }
            custom_recipes.append(new_recipe)
            saved_id = candidate_id

        # Persist custom recipes to file
        disk_data = {
            "default_recipe_id": default_id,
            "custom_recipes": custom_recipes
        }
        self.save_data(disk_data)

        res = self.load_data()
        res["saved_recipe_id"] = saved_id
        return res

    def set_default(self, recipe_id: str) -> Dict[str, Any]:
        """Sets the specified recipe id as active default."""
        data = self.load_data()
        all_ids = {r["id"] for r in data["recipes"]}
        if recipe_id not in all_ids:
            recipe_id = DEFAULT_RECIPE_ID

        custom_recipes = [r for r in data["recipes"] if not r.get("is_system", False)]
        disk_data = {
            "default_recipe_id": recipe_id,
            "custom_recipes": custom_recipes
        }
        self.save_data(disk_data)
        return self.load_data()

    def delete_recipe(self, recipe_id: str) -> Dict[str, Any]:
        """Deletes a custom recipe (system recipes cannot be deleted)."""
        data = self.load_data()
        custom_recipes = [r for r in data["recipes"] if not r.get("is_system", False)]
        default_id = data["default_recipe_id"]

        # Filter out recipe
        updated_custom = [r for r in custom_recipes if r["id"] != recipe_id]
        
        # If deleted recipe was default, fallback to system default
        if default_id == recipe_id:
            default_id = DEFAULT_RECIPE_ID

        disk_data = {
            "default_recipe_id": default_id,
            "custom_recipes": updated_custom
        }
        self.save_data(disk_data)
        return self.load_data()


recipe_manager = RecipeManager()
