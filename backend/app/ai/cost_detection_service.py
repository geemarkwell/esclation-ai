import logging
from app.ai.ai_init import get_client


class CostDetectionService:
    """AI service to detect cost-related content in ticket descriptions."""

    def __init__(self):
        self._client = None
        self._client_initialized = False
        self._client_error = None
        self.system_prompt = """You are a cost detection AI. Your only job is to determine if a ticket description mentions financial costs, pricing, or monetary values.

        Respond with EXACTLY one integer:
        - "2" if the description mentions any financial amounts, pricing, costs, fees, rates, or monetary values (escalate to urgent)
        - "1" if no financial information is mentioned (allow normal auto-assignment)

        Examples that should return 2:
        - "$100,000 deal"
        - "Charging $14/hr"
        - "costs £50"
        - "price is €200"
        - "budget of 1000"
        - "fee of $25"
        - "rate is $50/hour"
        - "invoice for $500"

        Examples that should return 1:
        - "Server is down"
        - "User can't login"
        - "Need to update software"
        - "Bug in the system"

        Respond with only: 1 or 2"""

    @property
    def client(self):
        """Lazy initialization of OpenAI client with error handling."""
        if not self._client_initialized:
            try:
                self._client = get_client()
                self._client_initialized = True
                if self._client_error:
                    logging.info("OpenAI client successfully initialized after previous errors")
                    self._client_error = None
            except Exception as e:
                self._client_initialized = True
                self._client_error = str(e)
                if "proxies" in str(e):
                    logging.error(f"OpenAI client initialization failed due to version compatibility: {e}")
                else:
                    logging.error(f"OpenAI client initialization failed: {e}")
                return None
        return self._client

    async def detect_cost_in_description(self, description: str) -> int:
        """
        Analyze ticket description to detect cost-related content.

        Args:
            description (str): The ticket description to analyze

        Returns:
            int: 2 if cost detected (escalate), 1 if no cost detected (normal flow)
        """
        if not description or not description.strip():
            raise ValueError("Ticket description is empty or missing - cannot perform cost detection")

        # Check if client is available
        if self.client is None:
            logging.error("OpenAI client not available, cost detection disabled")
            raise RuntimeError("OpenAI client initialization failed")

        response = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": description}
            ],
            max_tokens=3,
            temperature=0
        )

        result = response.choices[0].message.content.strip()

        # Log the analysis for debugging
        logging.info(f"AI Cost Analysis - Description: '{description[:100]}...' -> Result: {result}")

        # Parse the integer result
        if result == "2":
            return 2
        elif result == "1":
            return 1
        else:
            # If unexpected response, raise error instead of defaulting
            logging.error(f"Unexpected AI response: {result}")
            raise ValueError(f"Invalid AI response: {result}")

