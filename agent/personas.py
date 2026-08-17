import os
import json
import logging
import re
from typing import List, Dict, Any, Optional

logger = logging.getLogger("personas")

PERSONAS_STORAGE_PATH = os.getenv(
    "PERSONAS_STORAGE_PATH",
    os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "personas.json")
)

SYSTEM_PERSONAS: List[Dict[str, Any]] = [
    {
        "id": "urban-innovator",
        "name": "Urban Professional Innovator (Age 28–38)",
        "description": "Tech/creative professionals collaborating in a sunlit modern architectural studio with vibrant workspace aesthetics",
        "is_system": True,
        "demographic": "Diverse creative professionals in late 20s and 30s collaborating enthusiastically",
        "activity": "Brainstorming and reviewing digital creative assets in an open-concept sunlit architectural studio, floor-to-ceiling loft windows with warm natural morning illumination, stylish smart-casual attire, authentic smiling teamwork, and modern minimalist design aesthetics in soft background bokeh.",
        "hex_colors": ["#1A73E8", "#00A389", "#FBBC04", "#EA4335", "#202124"],
        "tags": {
            "Seasonality": "Spring 2026",
            "Campaign": "Innovation_Q2_Growth",
            "Demographic": "Young Professionals 28-38",
            "Product": "Digital Cloud Solutions"
        }
    },
    {
        "id": "family-milestones",
        "name": "Family Milestone Planner (Age 32–45)",
        "description": "Energetic family celebrating a happy weekend morning around a bright sunny kitchen island",
        "is_system": True,
        "demographic": "Multicultural couple in 30s with two energetic young children",
        "activity": "Preparing breakfast and laughing together around a bright modern kitchen island, warm morning sunlight streaming across organic wood surfaces, genuine laughing smiles, relaxed comfortable casual wardrobe with subtle brand accents.",
        "hex_colors": ["#00A389", "#1A73E8", "#FBBC04", "#34A853", "#E8F0FE"],
        "tags": {
            "Seasonality": "Summer 2026",
            "Campaign": "MomentsThatMatter_2026",
            "Demographic": "Young Families 30s",
            "Product": "Lifestyle & Family Services"
        }
    },
    {
        "id": "wellness-explorer",
        "name": "Active Lifestyle & Wellness (Age 45–60)",
        "description": "Mature couple hiking a scenic coastal trail at golden hour with joyful authentic expressions",
        "is_system": True,
        "demographic": "Active mature couple in 50s enjoying outdoor wellness",
        "activity": "Walking along a scenic coastal trail during golden hour, holding hands candidly, natural smiles, soft warm sunlight illuminating ocean waves with 50mm shallow depth-of-field and atmospheric breeze in hair.",
        "hex_colors": ["#E07A5F", "#3D405B", "#81B29A", "#F2CC8F", "#2B2D42"],
        "tags": {
            "Seasonality": "Year-Round",
            "Campaign": "Vitality_Wellness_2026",
            "Demographic": "Active Adults 45-60",
            "Product": "Health & Vitality Program"
        }
    },
    {
        "id": "creative-entrepreneur",
        "name": "Dynamic Creative Entrepreneur (Age 30–50)",
        "description": "Artisan business owner in a warm boutique studio workshop crafting products with focused pride",
        "is_system": True,
        "demographic": "Independent artisan entrepreneur in late 30s in boutique workshop",
        "activity": "Refining artisanal crafted products in a warm workshop with rich wood and brick textures, directional window light creating soft specular reflections on work surfaces, natural proud smile, authentic candid artisan focus.",
        "hex_colors": ["#4A6B82", "#8EAF9D", "#D7C49E", "#EAE7DC", "#2E3033"],
        "tags": {
            "Seasonality": "Autumn 2026",
            "Campaign": "Craft_Enterprise_2026",
            "Demographic": "Small Business Founders",
            "Product": "Commercial Services"
        }
    }
]

DEFAULT_PERSONA_ID = "urban-innovator"


class PersonaManager:
    def __init__(self, storage_path: str = PERSONAS_STORAGE_PATH):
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
        return re.sub(r"[-\s]+", "-", s) or "custom-persona"

    def load_data(self) -> Dict[str, Any]:
        """Loads personas and active default from disk, creating default state if missing."""
        if not os.path.exists(self.storage_path):
            initial_data = {
                "default_persona_id": DEFAULT_PERSONA_ID,
                "custom_personas": []
            }
            self.save_data(initial_data)
            return {
                "default_persona_id": DEFAULT_PERSONA_ID,
                "personas": list(SYSTEM_PERSONAS)
            }

        try:
            with open(self.storage_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            default_id = data.get("default_persona_id", DEFAULT_PERSONA_ID)
            custom_personas = data.get("custom_personas", [])

            # Merge system personas + custom personas
            combined = list(SYSTEM_PERSONAS)
            for cp in custom_personas:
                cp["is_system"] = False
                combined.append(cp)

            # Ensure valid default_id
            all_ids = {p["id"] for p in combined}
            if default_id not in all_ids:
                default_id = DEFAULT_PERSONA_ID

            return {
                "default_persona_id": default_id,
                "personas": combined
            }
        except Exception as e:
            logger.error(f"Error reading personas storage at {self.storage_path}: {e}")
            return {
                "default_persona_id": DEFAULT_PERSONA_ID,
                "personas": list(SYSTEM_PERSONAS)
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
            logger.error(f"Error saving personas storage at {self.storage_path}: {e}")
            return False

    def get_personas_payload(self) -> Dict[str, Any]:
        """Returns the full dictionary of personas and current default."""
        return self.load_data()

    def save_persona(self, persona_dict: Dict[str, Any], overwrite_id: Optional[str] = None) -> Dict[str, Any]:
        """Saves a new custom persona or updates an existing custom persona."""
        data = self.load_data()
        custom_personas = [p for p in data["personas"] if not p.get("is_system", False)]
        default_id = data["default_persona_id"]

        name = persona_dict.get("name", "").strip() or "Untitled Persona"
        target_id = overwrite_id

        # If overwriting existing custom persona
        existing_idx = None
        if target_id:
            for idx, p in enumerate(custom_personas):
                if p["id"] == target_id:
                    existing_idx = idx
                    break

        if existing_idx is not None:
            # Update existing custom persona
            updated_persona = {
                **persona_dict,
                "id": target_id,
                "name": name,
                "is_system": False
            }
            custom_personas[existing_idx] = updated_persona
            saved_id = target_id
        else:
            # Generate new unique id
            base_id = self._slugify(name)
            candidate_id = base_id
            existing_all_ids = {p["id"] for p in SYSTEM_PERSONAS} | {p["id"] for p in custom_personas}
            counter = 1
            while candidate_id in existing_all_ids:
                candidate_id = f"{base_id}-{counter}"
                counter += 1

            new_persona = {
                **persona_dict,
                "id": candidate_id,
                "name": name,
                "is_system": False
            }
            custom_personas.append(new_persona)
            saved_id = candidate_id

        # Persist custom personas to file
        disk_data = {
            "default_persona_id": default_id,
            "custom_personas": custom_personas
        }
        self.save_data(disk_data)

        res = self.load_data()
        res["saved_persona_id"] = saved_id
        return res

    def set_default(self, persona_id: str) -> Dict[str, Any]:
        """Sets the specified persona id as active default."""
        data = self.load_data()
        all_ids = {p["id"] for p in data["personas"]}
        if persona_id not in all_ids:
            persona_id = DEFAULT_PERSONA_ID

        custom_personas = [p for p in data["personas"] if not p.get("is_system", False)]
        disk_data = {
            "default_persona_id": persona_id,
            "custom_personas": custom_personas
        }
        self.save_data(disk_data)
        return self.load_data()

    def delete_persona(self, persona_id: str) -> Dict[str, Any]:
        """Deletes a custom persona (system personas cannot be deleted)."""
        data = self.load_data()
        custom_personas = [p for p in data["personas"] if not p.get("is_system", False)]
        default_id = data["default_persona_id"]

        # Filter out persona
        updated_custom = [p for p in custom_personas if p["id"] != persona_id]

        # If deleted persona was default, fallback to system default
        if default_id == persona_id:
            default_id = DEFAULT_PERSONA_ID

        disk_data = {
            "default_persona_id": default_id,
            "custom_personas": updated_custom
        }
        self.save_data(disk_data)
        return self.load_data()


persona_manager = PersonaManager()
