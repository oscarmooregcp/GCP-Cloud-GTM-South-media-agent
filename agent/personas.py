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
        "id": "aven-property-room-portfolios",
        "name": "Property & Room Portfolios (PMTG & Travel Feeds)",
        "description": "Generate highly accurate, standardized property visuals to match dynamic search intent across Performance Max for Travel Goals (PMTG) and Search Ads.",
        "is_system": True,
        "demographic": "High-intent travelers searching across Performance Max for Travel Goals (PMTG) & Travel Feeds (featuring a subtle background guest establishing scale and warmth)",
        "activity": "A professional architectural photograph of a luxury hotel suite and sunlit terrace in a premier destination. Bright natural morning light, clean lines, symmetrical composition, realistic linen and marble textures, high-end interior design, 8k resolution. In the soft-focus background, a guest is seated comfortably by the floor-to-ceiling glass window enjoying a morning espresso, providing subtle human scale and warmth without being the primary focus of the architectural room composition.",
        "hex_colors": ["#ED6E48", "#2D2C2C", "#F5F1E8", "#4A4A4A", "#FFFFFF"],
        "tags": {
            "Category": "Property & Room Portfolios",
            "Target_Channels": "PMTG, Travel Feeds in Search Ads",
            "Strategic_Goal": "Standardized property visuals matching dynamic search intent",
            "Campaign": "PMTG_Travel_Feeds_2026"
        }
    },
    {
        "id": "aven-lifestyle-experiential",
        "name": "Lifestyle & Experiential Imagery (Demand Gen & Social)",
        "description": "Capture high-funnel interest across Demand Gen Campaigns (YouTube, Discover, Gmail) and Social Media Ads by depicting authentic, premium guest experiences.",
        "is_system": True,
        "demographic": "Affluent travelers and couples enjoying experiential luxury hospitality",
        "activity": "A lifestyle photograph of modern guests enjoying a rooftop infinity pool and private cabana lounge at a luxury resort. Warm golden hour lighting, candid and natural emotion, shallow depth of field, vibrant colors, cinematic, highly detailed.",
        "hex_colors": ["#ED6E48", "#1D3557", "#F5F1E8", "#E5DAC9", "#FFFFFF"],
        "tags": {
            "Category": "Lifestyle & Experiential Imagery",
            "Target_Channels": "Demand Gen (YouTube, Discover, Gmail), Social Ads",
            "Strategic_Goal": "Capture high-funnel interest by depicting authentic, premium guest experiences",
            "Campaign": "DemandGen_Social_2026"
        }
    },
    {
        "id": "aven-retailing-upsell-assets",
        "name": "Retailing & Upsell Assets (Booking Engine & Checkout)",
        "description": "Drive high-margin ancillary revenue on Booking Engine Retailing and Upsell Checkout Screens by making add-on products look enticing.",
        "is_system": True,
        "demographic": "Guests at the point of booking and checkout customizing their stay",
        "activity": "An elegant close-up product photograph of a luxury hotel upsell: a chilled bottle of premium champagne on a silver tray with fresh strawberries and crystal flutes in a penthouse suite with soft candlelit ambiance. Soft focus background, high-end editorial food/wellbeing photography style.",
        "hex_colors": ["#ED6E48", "#6B1D2F", "#D4AF37", "#2D2C2C", "#FFFFFF"],
        "tags": {
            "Category": "Retailing & Upsell Assets",
            "Target_Channels": "Booking Engine Retailing, Upsell Checkout Screens",
            "Strategic_Goal": "Drive high-margin ancillary revenue by making add-on products look enticing",
            "Campaign": "Booking_Engine_Upsell_2026"
        }
    },
    {
        "id": "aven-b2b-agent-visuals",
        "name": "B2B Agent Visuals (GDS Marketing & PromoSpots)",
        "description": "Present high-impact, professional property 'hero' shots to capture travel agents at the point of sale on GDS Marketing and PromoSpots.",
        "is_system": True,
        "demographic": "Global B2B travel agents, corporate buyers, and travel trade advisors",
        "activity": "An iconic, high-impact exterior hero shot of a modern luxury hotel building during twilight. Dramatic sky, glowing interior and exterior lights, reflecting on an architectural water feature, ultra-professional commercial hospitality photography, epic scale.",
        "hex_colors": ["#1D3557", "#ED6E48", "#2D2C2C", "#8C92AC", "#FFFFFF"],
        "tags": {
            "Category": "B2B Agent Visuals",
            "Target_Channels": "GDS Marketing, PromoSpots",
            "Strategic_Goal": "Present high-impact, professional property hero shots to capture travel agents at point of sale",
            "Campaign": "GDS_B2B_PromoSpots_2026"
        }
    }
]

DEFAULT_PERSONA_ID = "aven-property-room-portfolios"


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
