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
        "id": "aven-modern-hotelier-host",
        "name": "Tech-Forward Hotelier & Smart Check-In Host (Guest Experience)",
        "description": "Modern hotelier and front-desk team greeting arriving guests in a sunlit architectural lobby with soaring ceilings, holding a sleek digital tablet displaying Aven SynXis to personalize room selection and check-in.",
        "is_system": True,
        "demographic": "Modern hospitality professional (Age 28–40) and guest experience team in contemporary luxury hotel lobby",
        "activity": "Standing warmly in a sunlit boutique hotel lobby with soaring limestone walls and terracotta architectural accents, holding a sleek digital tablet running the Aven SynXis commerce interface, delivering frictionless personalized check-in and curated room orientation to delighted arriving guests, genuine warm smiles.",
        "hex_colors": ["#ED6E48", "#2D2C2C", "#F5F1E8", "#4A4A4A", "#FFFFFF"],
        "tags": {
            "Seasonality": "Year-Round",
            "Campaign": "Aven_Modern_Hotelier_2026",
            "Demographic": "Hospitality Leaders & Hosts",
            "Product": "Aven SynXis Commerce Platform"
        }
    },
    {
        "id": "aven-revenue-director-pricing",
        "name": "Director of Revenue & AI Dynamic Pricing (Commercial Strategy)",
        "description": "Director of Revenue in an executive hotel management suite analyzing real-time Aven SynXis dynamic pricing curves, room rate elasticity models, and live booking velocity across global channels on an ultra-wide display.",
        "is_system": True,
        "demographic": "Director of Revenue (Age 32–48) in a modern luxury resort management suite",
        "activity": "Reviewing real-time AI revenue optimization models, dynamic rate elasticity curves, and multi-channel booking pace on an ultra-wide curved workstation display in an executive glass-walled resort office, warm morning natural light streaming across walnut desk, pointing to automated RevPAR growth charts with a confident smile celebrating record ADR lift.",
        "hex_colors": ["#ED6E48", "#1E1D1D", "#F5F1E8", "#4A4A4A", "#FFFFFF"],
        "tags": {
            "Seasonality": "Year-Round",
            "Campaign": "Aven_Revenue_Intelligence_2026",
            "Demographic": "Revenue Directors & GMs",
            "Product": "SynXis AI Dynamic Pricing"
        }
    },
    {
        "id": "aven-concierge-ancillary-upsell",
        "name": "Experience Concierge & Ancillary Retailing (High-Margin Upselling)",
        "description": "Luxury concierge ambassador presenting personalized ancillary add-ons (penthouse terrace upgrades, private cabanas, curated culinary tastings) on an Aven tablet to guests in an architectural hotel lounge.",
        "is_system": True,
        "demographic": "Sophisticated hotel concierge ambassador (Age 30–45) and affluent couple in a designer hotel lounge",
        "activity": "Seated with guests at an elegant lounge table, demonstrating customized experiential upgrades—private sunset cabanas, penthouse suite enhancements, and farm-to-table chef tastings—on a sleek Aven retailing tablet, warm ambient lighting reflecting on polished marble, guests excitedly selecting bespoke add-ons that generate direct ancillary hotel revenue.",
        "hex_colors": ["#ED6E48", "#2D2C2C", "#F5F1E8", "#E5DAC9", "#FFFFFF"],
        "tags": {
            "Seasonality": "Summer/Fall 2026",
            "Campaign": "Aven_Ancillary_Retailing_Lift",
            "Demographic": "Concierge & Experience Leads",
            "Product": "Aven SynXis Retailing Engine"
        }
    },
    {
        "id": "aven-distribution-tech-lead",
        "name": "VP of Hospitality Tech & CRS Distribution (Multi-Channel Pipeline)",
        "description": "Hospitality technology architect in a luxury hotel operations center monitoring real-time global reservation distribution pipelines, GDS connectivity, and zero-latency channel sync across 35,000+ rooms.",
        "is_system": True,
        "demographic": "Enterprise hospitality technology leader and systems architect (Age 35–52)",
        "activity": "Collaborating with colleagues in a state-of-the-art hotel operations command center, analyzing live global reservation pipelines, OTA distribution throughput, and instant direct reservation sync on multi-screen displays, floor-to-ceiling city panorama at dusk, focused energy driving seamless international distribution.",
        "hex_colors": ["#ED6E48", "#1D3557", "#2D2C2C", "#8C92AC", "#FFFFFF"],
        "tags": {
            "Seasonality": "Year-Round",
            "Campaign": "Aven_Global_Distribution_Power",
            "Demographic": "Hospitality Tech & Distribution",
            "Product": "SynXis Central Reservation System (CRS)"
        }
    },
    {
        "id": "aven-mobile-guest-commerce",
        "name": "Mobile Direct Booking & 1-Tap Stay Customization (Direct Hotel Commerce)",
        "description": "Discerning guest in a sunlit oceanfront suite using their smartphone to instantly reserve exclusive stay amenities and customized upgrades via Aven's AI-enabled direct booking engine.",
        "is_system": True,
        "demographic": "Tech-savvy luxury guest (Age 28–45) relaxing in a designer oceanfront suite",
        "activity": "Lounging on a plush sofa in a luxury suite overlooking ocean vistas, effortlessly customizing stay amenities, room service, and private yacht excursions with one tap on a smartphone displaying Aven's sleek direct commerce app, natural golden hour sunlight illuminating linen textures, serene smile highlighting frictionless direct booking without 3rd-party commissions.",
        "hex_colors": ["#ED6E48", "#1D3557", "#5C6B52", "#F5F1E8", "#FFFFFF"],
        "tags": {
            "Seasonality": "Spring/Summer 2026",
            "Campaign": "Aven_Direct_Booking_Conversion",
            "Demographic": "High-Value Direct Bookers",
            "Product": "Aven Direct Booking Engine"
        }
    },
    {
        "id": "aven-owner-boardroom-roi",
        "name": "Hotel Managing Director & Ownership Group (Commercial ROI & Profit Margin)",
        "description": "Hotel general manager and ownership partners in a panoramic boardroom reviewing annual profit margin expansion and direct booking revenue lift powered by Aven Hospitality.",
        "is_system": True,
        "demographic": "Hotel Managing Director and Ownership Partners (Age 38–58) in an executive boardroom",
        "activity": "Presenting annual commercial performance to hotel ownership partners around a sleek conference table, large architectural digital display highlighting double-digit direct revenue growth, reduced OTA commission fees, and automated channel yield delivered by Aven, warm ambient twilight lighting overlooking skyline, confident smiles celebrating commercial success.",
        "hex_colors": ["#ED6E48", "#2D2C2C", "#D4AF37", "#4A4A4A", "#FFFFFF"],
        "tags": {
            "Seasonality": "Year-Round",
            "Campaign": "Aven_Enterprise_ROI_Growth",
            "Demographic": "Hotel Owners & General Managers",
            "Product": "Aven Enterprise Commerce Suite"
        }
    }
]

DEFAULT_PERSONA_ID = "aven-modern-hotelier-host"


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
