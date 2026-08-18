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
        "id": "marriott-bonvoy-resort",
        "name": "Marriott Bonvoy Luxury Resort Escapes (Age 28–45)",
        "description": "Affluent couple enjoying sunset cocktails by a cliffside infinity pool overlooking the azure ocean",
        "is_system": True,
        "demographic": "Young affluent couple in late 20s and 30s relaxing at a luxury Marriott Bonvoy oceanfront resort",
        "activity": "Enjoying craft tropical cocktails at golden hour beside a cliffside infinity pool overlooking the turquoise ocean, warm radiant sunset light illuminating sleek teak loungers, joyful authentic conversation, elegant linen resort wear, soft ocean bokeh in background.",
        "hex_colors": ["#FF9662", "#B41F3A", "#00778B", "#C29B38", "#F5F2EB"],
        "tags": {
            "Seasonality": "Summer 2026",
            "Campaign": "WhereCanWeTakeYou_2026",
            "Demographic": "Luxury Travelers 28-45",
            "Product": "Marriott Bonvoy Resort Escapes"
        }
    },
    {
        "id": "marriott-business-traveler",
        "name": "Executive Global Business Traveler (Age 32–55)",
        "description": "Dynamic executive working in a sunlit architectural hotel lobby lounge with floor-to-ceiling glass",
        "is_system": True,
        "demographic": "Modern professional executive in a premium Marriott hotel business lounge and atrium",
        "activity": "Collaborating productively on a laptop in a sunlit modern architectural hotel atrium lounge, floor-to-ceiling glass architecture with warm ambient lighting, tailored smart-casual suit, confident relaxed smile, artisanal coffee on marble table.",
        "hex_colors": ["#51748B", "#B41F3A", "#1C1C1C", "#C29B38", "#F8FAFC"],
        "tags": {
            "Seasonality": "Year-Round",
            "Campaign": "BusinessTravel_Reimagined",
            "Demographic": "Global Executives & Leaders",
            "Product": "Marriott Executive Suites & Lounges"
        }
    },
    {
        "id": "marriott-stregis-luxury",
        "name": "The Ritz-Carlton & St. Regis Signature Luxury (Age 35–60)",
        "description": "Sophisticated guests in evening elegance attending a champagne reception in a vaulted grand salon",
        "is_system": True,
        "demographic": "Chic high-net-worth guests enjoying fine dining and evening celebrations in a premier luxury hotel lounge",
        "activity": "Celebrating in a magnificent vaulted luxury hotel grand salon with crystal chandeliers, golden champagne flutes, rich marble and mahogany architectural textures, warm ambient tungsten illumination, radiant sophisticated smiles.",
        "hex_colors": ["#1C1C1C", "#C29B38", "#861F41", "#D4AF37", "#FFFFFF"],
        "tags": {
            "Seasonality": "Autumn/Winter 2026",
            "Campaign": "TimelessElegance_2026",
            "Demographic": "High-Net-Worth Travelers",
            "Product": "St. Regis & Ritz-Carlton Suites"
        }
    },
    {
        "id": "marriott-family-vacation",
        "name": "Marriott Vacation Club & Family Getaway (Age 30–50)",
        "description": "Multi-generational family enjoying breakfast on a private villa patio surrounded by lush tropical gardens",
        "is_system": True,
        "demographic": "Multi-generational family (parents, children, and grandparents) enjoying a premium resort villa vacation",
        "activity": "Sharing a joyful breakfast together on a private resort villa patio surrounded by lush tropical gardens, warm morning sunlight streaming through palm leaves, happy genuine laughter, relaxed resort lifestyle.",
        "hex_colors": ["#B41F3A", "#FF9662", "#00778B", "#C29B38", "#F5F2EB"],
        "tags": {
            "Seasonality": "Summer 2026",
            "Campaign": "FamilyMoments_Marriott",
            "Demographic": "Families & Multi-Gen Groups",
            "Product": "Marriott Vacation Club Villas"
        }
    }
]

DEFAULT_PERSONA_ID = "marriott-bonvoy-resort"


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
