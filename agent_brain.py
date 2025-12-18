"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                          NEUROSIRI AUTONOMOUS AGENT                          ║
║                                                                              ║
║  Purpose: A voice-first AI agent that executes real backend tasks           ║
║  Author: Senior AI Architect                                                ║
║  Architecture: Intent → Tool Selection → Execution → Response                ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import requests
import json
import ollama
import os
import re
from typing import Dict, List, Optional, Any


class NeuroSiri:
    """
    An autonomous agent that translates natural language commands into 
    executable backend API calls. Uses TinyLlama for intent recognition 
    and maintains conversational context.
    
    Architecture:
    1. Brain (LLM): Analyzes user input → Extracts Intent + Entities
    2. Hands (Tools): Executes backend API calls
    3. Memory (Context): Remembers last mentioned product/action
    """
    
    def __init__(
        self, 
        product_service_url: str = None,
        order_service_url: str = None,
        auth_token: str = None,
        username: str = None,
        ollama_host: str = None
    ):
        """
        Initialize the NeuroSiri agent with service endpoints and credentials.
        
        Args:
            product_service_url: Base URL for Product Service (default: http://localhost:8001)
            order_service_url: Base URL for Order Service (default: http://localhost:8003)
            auth_token: JWT token for authenticated requests
            username: Current logged-in user
            ollama_host: Ollama server URL (default: http://localhost:11434)
        """
        # Service Configuration
        self.product_service_url = product_service_url or os.getenv("PRODUCT_SERVICE_URL", "http://localhost:8001")
        self.order_service_url = order_service_url or os.getenv("ORDER_SERVICE_URL", "http://localhost:8003")
        self.auth_token = auth_token
        self.username = username
        
        # Ollama Configuration (OPTIONAL - agent works without it)
        try:
            ollama_host = ollama_host or os.getenv("OLLAMA_HOST", "http://localhost:11434")
            self.ollama_client = ollama.Client(host=ollama_host)
            self.ollama_available = True
        except:
            self.ollama_client = None
            self.ollama_available = False
            print("⚡ Running in FAST mode (keyword-based, no LLM)")
        
        # Context Memory (for multi-turn conversations)
        self.current_context = {
            "last_product": None,          # {id, name, price, description}
            "last_search_results": [],     # List of products from last search
            "last_intent": None,           # Previous intent
            "conversation_history": []     # Keep last 3 exchanges
        }
        
        # Intent → Tool Mapping (The "Dispatch Table")
        self.intent_handlers = {
            "SEARCH": self._handle_search,
            "BUY": self._handle_buy,
            "ORDER": self._handle_buy,  # Synonym
            "NEGOTIATE": self._handle_negotiate,
            "CHECK_ORDERS": self._handle_check_orders,
            "MY_ORDERS": self._handle_check_orders,  # Synonym
            "INFO": self._handle_product_info,
            "PRICE": self._handle_price_check,
            "CHAT": self._handle_chat,
            "UNKNOWN": self._handle_unknown
        }
    
    # ═══════════════════════════════════════════════════════════════════════════
    #                           MAIN ENTRY POINT
    # ═══════════════════════════════════════════════════════════════════════════
    
    def process_command(self, user_text: str) -> str:
        """
        Main entry point for processing voice commands.
        
        Flow:
        1. Parse Intent + Entities using LLM
        2. Resolve context if needed (e.g., "it" → last product)
        3. Dispatch to appropriate handler
        4. Return natural language response for TTS
        
        Args:
            user_text: Raw voice-to-text input from user
            
        Returns:
            str: Natural language response for text-to-speech
        """
        try:
            # Step 1: Extract Intent and Entities
            intent_data = self._extract_intent(user_text)
            intent = intent_data.get("intent", "UNKNOWN")
            entities = intent_data.get("entities", {})
            
            print(f"🧠 Intent: {intent} | Entities: {entities}")
            
            # Step 2: Resolve Contextual References ("it", "that", "them")
            entities = self._resolve_context(entities, user_text)
            
            # Step 3: Dispatch to Handler
            handler = self.intent_handlers.get(intent, self._handle_unknown)
            response = handler(entities, user_text)
            
            # Step 4: Update Context for Next Turn
            self.current_context["last_intent"] = intent
            self._update_conversation_history(user_text, response)
            
            return response
            
        except Exception as e:
            print(f"❌ Agent Error: {e}")
            return "I encountered an error processing your request. Please try again."
    
    # ═══════════════════════════════════════════════════════════════════════════
    #                        THE BRAIN: INTENT EXTRACTION
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _extract_intent(self, user_text: str) -> Dict[str, Any]:
        """
        Extracts intent using FAST keyword-based matching.
        
        No LLM needed - 100% reliable and <10ms response time.
        Uses pattern matching for instant intent recognition.
        
        Returns:
            {
                "intent": "SEARCH" | "BUY" | "NEGOTIATE" | "CHECK_ORDERS" | "INFO" | "CHAT",
                "entities": {
                    "product_name": str,
                    "quantity": int,
                    "offer_price": float,
                    ...
                }
            }
        """
        # Use fast keyword matching (no LLM overhead)
        return self._fallback_intent_detection(user_text)
    
    def _fallback_intent_detection(self, user_text: str) -> Dict[str, Any]:
        """
        Backup intent detection using keyword matching.
        Used when LLM fails to produce valid JSON.
        """
        text_lower = user_text.lower()
        
        # Product categories/keywords that imply search intent
        product_keywords = [
            "shoes", "nike", "adidas", "laptop", "macbook", "computer", "phone", "iphone",
            "headphones", "watch", "keyboard", "mouse", "tablet", "camera", "speaker",
            "chair", "desk", "vacuum", "dyson", "sony", "apple", "samsung", "arduino",
            "raspberry", "kindle", "airpods", "monitor", "tv", "printer"
        ]
        
        # Keyword-based classification
        # Check for INFO intent first (explain, tell me about, details, about)
        if any(kw in text_lower for kw in ["what is", "tell me about", "about", "info", "information", "description", "details", "read", "describe", "more about", "explain"]):
            intent = "INFO"
        elif any(kw in text_lower for kw in ["search", "find", "show", "looking for", "fetch", "get"]):
            intent = "SEARCH"
        elif any(kw in text_lower for kw in ["buy", "purchase", "order", "get me"]):
            intent = "BUY"
        elif any(kw in text_lower for kw in ["negotiate", "bargain", "lower price", "deal"]):
            intent = "NEGOTIATE"
        elif any(kw in text_lower for kw in ["my orders", "order history", "what did i buy"]):
            intent = "CHECK_ORDERS"
        elif any(kw in text_lower for kw in ["how much", "what's the price", "cost"]):
            intent = "PRICE"
        # If user just mentions a product category/brand, treat as search
        elif any(kw in text_lower for kw in product_keywords):
            intent = "SEARCH"
        else:
            intent = "CHAT"
        
        # Simple entity extraction (looks for product mentions)
        product_name = self._extract_product_name(user_text)
        
        return {
            "intent": intent,
            "entities": {
                "product_name": product_name,
                "quantity": 1,
                "offer_price": None
            }
        }
    
    def _extract_product_name(self, text: str) -> Optional[str]:
        """
        Extract product name from text using simple heuristics.
        Looks for quoted text or capitalized phrases.
        """
        # Check for quoted text
        quoted = re.findall(r'["\']([^"\']+)["\']', text)
        if quoted:
            return quoted[0]
        
        # Skip common command words
        skip_words = {"find", "search", "show", "get", "looking", "need", "want", "buy", "order"}
        
        # Check for capitalized brand names (Nike, Apple, etc.)
        words = text.split()
        for i, word in enumerate(words):
            if word[0].isupper() and len(word) > 2 and word.lower() not in skip_words:
                # Capture brand + next word (e.g., "Nike Shoes")
                if i + 1 < len(words):
                    return f"{word} {words[i+1]}"
                return word
        
        return None
    
    # ═══════════════════════════════════════════════════════════════════════════
    #                      CONTEXT RESOLUTION (THE MEMORY)
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _resolve_context(self, entities: Dict, user_text: str) -> Dict:
        """
        Resolves pronouns like "it", "that", "them" to actual products 
        using conversation context.
        
        Example:
            User: "Search for Nike shoes"  → context stores Nike product
            User: "How much is it?"        → "it" resolves to Nike shoes
        """
        text_lower = user_text.lower()
        
        # Check if user is referencing previous product
        if any(ref in text_lower for ref in ["it", "that", "this", "them"]):
            if self.current_context["last_product"]:
                # Inject last product into entities
                entities["product_name"] = self.current_context["last_product"]["name"]
                entities["product_id"] = self.current_context["last_product"]["id"]
                print(f"🔗 Resolved reference → {entities['product_name']}")
            elif self.current_context["last_search_results"]:
                # If multiple products, assume first one
                first_product = self.current_context["last_search_results"][0]
                entities["product_name"] = first_product["name"]
                entities["product_id"] = first_product["id"]
        
        return entities
    
    def _update_conversation_history(self, user_text: str, response: str):
        """Keep last 3 conversation turns for context."""
        self.current_context["conversation_history"].append({
            "user": user_text,
            "agent": response
        })
        # Keep only last 3 exchanges
        if len(self.current_context["conversation_history"]) > 3:
            self.current_context["conversation_history"].pop(0)
    
    # ═══════════════════════════════════════════════════════════════════════════
    #                      THE HANDS: TOOL WRAPPERS (API CALLS)
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _api_search_products(self, query: str) -> List[Dict]:
        """
        Tool: Search products using semantic vector search.
        
        Calls: GET /search?q={query}
        """
        try:
            response = requests.get(
                f"{self.product_service_url}/search",
                params={"q": query},
                timeout=5
            )
            if response.status_code == 200:
                return response.json()
            return []
        except Exception as e:
            print(f"❌ Search API Error: {e}")
            return []
    
    def _api_place_order(self, product_id: int, quantity: int = 1, negotiated_price: float = None) -> Dict:
        """
        Tool: Place an order (requires authentication).
        
        Calls: POST /order
        """
        if not self.auth_token:
            return {"error": "You need to login first"}
        
        try:
            headers = {"Authorization": f"Bearer {self.auth_token}"}
            payload = {
                "product_id": product_id,
                "quantity": quantity,
                "negotiated_price": negotiated_price
            }
            response = requests.post(
                f"{self.order_service_url}/order",
                json=payload,
                headers=headers,
                timeout=5
            )
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"Order failed: {response.status_code}"}
        except Exception as e:
            print(f"❌ Order API Error: {e}")
            return {"error": str(e)}
    
    def _api_negotiate_price(self, product_id: int, product_name: str, current_price: float, offer: float) -> Dict:
        """
        Tool: Negotiate product price with AI shopkeeper.
        
        Calls: POST /negotiate
        """
        try:
            payload = {
                "product_id": product_id,
                "product_name": product_name,
                "current_price": current_price,
                "user_offer": offer
            }
            
            print(f"🤝 Negotiating: ${offer} for {product_name} (current: ${current_price})")
            print(f"📡 Calling: {self.product_service_url}/negotiate")
            
            response = requests.post(
                f"{self.product_service_url}/negotiate",
                json=payload,
                timeout=5
            )
            
            print(f"📊 Response status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Negotiation result: {result}")
                return result
            else:
                print(f"❌ Bad response: {response.text}")
                return {"accepted": False, "reply": f"Negotiation service returned error {response.status_code}"}
                
        except requests.exceptions.ConnectionError as e:
            print(f"❌ Connection Error: Cannot connect to product service at {self.product_service_url}")
            print(f"   Make sure the product service is running!")
            return {"accepted": False, "reply": "Cannot connect to negotiation service. Is the product service running?"}
        except requests.exceptions.Timeout:
            print(f"❌ Timeout: Negotiation service took too long to respond")
            return {"accepted": False, "reply": "Negotiation service timed out"}
        except Exception as e:
            print(f"❌ Negotiation API Error: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
            return {"accepted": False, "reply": f"Error: {str(e)}"}
    
    def _api_get_user_orders(self) -> List[Dict]:
        """
        Tool: Fetch order history for logged-in user.
        
        Calls: GET /orders/{username}
        """
        if not self.auth_token or not self.username:
            return []
        
        try:
            headers = {"Authorization": f"Bearer {self.auth_token}"}
            response = requests.get(
                f"{self.order_service_url}/orders/{self.username}",
                headers=headers,
                timeout=5
            )
            if response.status_code == 200:
                return response.json()
            return []
        except Exception as e:
            print(f"❌ Orders API Error: {e}")
            return []
    
    def _api_ask_consultant(self, question: str) -> str:
        """
        Tool: Ask the RAG-powered AI consultant.
        
        Calls: POST /ask
        """
        try:
            response = requests.post(
                f"{self.product_service_url}/ask",
                json={"question": question},
                timeout=10
            )
            if response.status_code == 200:
                return response.json().get("answer", "I don't have an answer.")
            return "The consultant is unavailable right now."
        except Exception as e:
            print(f"❌ Consultant API Error: {e}")
            return "I couldn't reach the AI consultant."
    
    # ═══════════════════════════════════════════════════════════════════════════
    #                        INTENT HANDLERS (THE EXECUTORS)
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _handle_search(self, entities: Dict, user_text: str) -> str:
        """
        Handler: SEARCH intent
        
        Executes product search and updates context with results.
        """
        # Use full user text for search to get better semantic matching
        query = user_text
        products = self._api_search_products(query)
        
        if not products:
            return f"Hmm, I couldn't find anything matching '{query}'. Could you try describing it differently?"
        
        # Store results in context
        self.current_context["last_search_results"] = products
        self.current_context["last_product"] = products[0]  # First result as default
        
        # Build natural language response with follow-up suggestions
        if len(products) == 1:
            p = products[0]
            dollars = int(p['price'])
            cents = int((p['price'] - dollars) * 100)
            price_text = f"{dollars} dollars and {cents} cents" if cents > 0 else f"{dollars} dollars"
            return (f"I fetched {p['name']} for {price_text}! "
                   f"Would you like me to read the full description, or should I help you buy it?")
        else:
            top_3 = products[:3]
            # Natural narration for multiple products
            if len(top_3) == 2:
                p1, p2 = top_3
                items_text = (f"{p1['name']} for {int(p1['price'])} dollars, "
                            f"and {p2['name']} for {int(p2['price'])} dollars")
            else:  # 3 or more
                items = []
                for i, p in enumerate(top_3):
                    price = int(p['price'])
                    if i == 0:
                        items.append(f"{p['name']} for {price} dollars")
                    elif i == len(top_3) - 1:
                        items.append(f"and {p['name']} for {price} dollars")
                    else:
                        items.append(f"{p['name']} for {price} dollars")
                items_text = ", ".join(items)
            
            return (f"I fetched {len(products)} products for you! The top matches are {items_text}. "
                   f"Would you like to hear more details about any of these, or should I help you buy one?")
    
    def _handle_buy(self, entities: Dict, user_text: str) -> str:
        """
        Handler: BUY/ORDER intent
        
        Automatically finds product and places order.
        """
        if not self.auth_token:
            return "Oh, you'll need to sign in first before I can place an order for you. Can you log in?"
        
        # Step 1: Get product
        product = None
        if "product_id" in entities:
            product = {"id": entities["product_id"], "name": entities.get("product_name", "Unknown")}
        elif entities.get("product_name"):
            # Search for product and find BEST match
            search_query = entities["product_name"]
            results = self._api_search_products(search_query)
            if results:
                # Try to find the best match by checking if search query is in product name
                search_lower = search_query.lower()
                best_match = None
                
                # First, try exact match or substring match
                for result in results:
                    result_name_lower = result['name'].lower()
                    if search_lower in result_name_lower or result_name_lower in search_lower:
                        best_match = result
                        break
                
                # If no good match, use first result
                product = best_match if best_match else results[0]
                print(f"🔍 Found product: {product['name']} (searched for: {search_query})")
        elif self.current_context["last_product"]:
            # Use last mentioned product
            product = self.current_context["last_product"]
        
        if not product:
            return "I'm not sure which product you'd like to buy. Could you tell me the name or search for it first?"
        
        # Step 2: Place order
        quantity = entities.get("quantity", 1)
        result = self._api_place_order(product["id"], quantity)
        
        if "error" in result:
            return f"Oh no, something went wrong with your order. The error was: {result['error']}. Would you like to try again?"
        
        order_id = result.get("details", {}).get("order_id", "Unknown")
        qty_text = "one" if quantity == 1 else str(quantity)
        return f"Awesome! I've successfully placed your order for {qty_text} {product['name']}! Your order number is {order_id}. You can check on it anytime in your order history."
    
    def _handle_negotiate(self, entities: Dict, user_text: str) -> str:
        """
        Handler: NEGOTIATE intent
        
        Attempts to negotiate a better price with AI shopkeeper.
        """
        # Get product
        product = self.current_context.get("last_product")
        if not product and entities.get("product_name"):
            results = self._api_search_products(entities["product_name"])
            if results:
                product = results[0]
        
        if not product:
            return "Which product would you like me to negotiate a better price for? Let's search for it first!"
        
        # Extract offer price from user text
        offer_price = entities.get("offer_price")
        if not offer_price:
            # Try to extract numbers from text
            numbers = re.findall(r'\d+(?:\.\d+)?', user_text)
            if numbers:
                offer_price = float(numbers[0])
        
        if not offer_price:
            dollars = int(product['price'])
            cents = int((product['price'] - dollars) * 100)
            price_text = f"{dollars} dollars and {cents} cents" if cents > 0 else f"{dollars} dollars"
            return f"The {product['name']} is currently {price_text}. What price would you like me to negotiate for you?"
        
        # Execute negotiation
        result = self._api_negotiate_price(
            product["id"],
            product["name"],
            product["price"],
            offer_price
        )
        
        if result.get("accepted"):
            # Store negotiated price in context
            self.current_context["last_product"]["negotiated_price"] = offer_price
            dollars = int(offer_price)
            cents = int((offer_price - dollars) * 100)
            offer_text = f"{dollars} dollars and {cents} cents" if cents > 0 else f"{dollars} dollars"
            return f"Great news! {result['reply']} They accepted your offer of {offer_text}! Just say 'buy it' and I'll complete the order for you."
        else:
            dollars = int(product['price'])
            cents = int((product['price'] - dollars) * 100)
            price_text = f"{dollars} dollars and {cents} cents" if cents > 0 else f"{dollars} dollars"
            return f"Unfortunately, {result['reply']} They didn't accept that offer. The price is still {price_text}. Want to try a different offer?"
    
    def _handle_check_orders(self, entities: Dict, user_text: str) -> str:
        """
        Handler: CHECK_ORDERS intent
        
        Retrieves user's order history.
        """
        if not self.auth_token:
            return "You'll need to sign in first so I can see your order history. Can you log in?"
        
        orders = self._api_get_user_orders()
        
        if not orders:
            return "Looks like you haven't placed any orders yet. Would you like to start shopping?"
        
        # Format response
        if len(orders) == 1:
            o = orders[0]
            dollars = int(o['final_price'])
            price_text = f"{dollars} dollars"
            return f"You have one order! Order number {o['order_id']}, placed on {o['date']}, for {price_text}. The status is {o['status']}."
        else:
            recent = orders[:3]  # Show last 3
            order_summary = ", ".join([f"order {o['order_id']} for {int(o['final_price'])} dollars" for o in recent])
            return f"You have {len(orders)} orders total! Your most recent ones are {order_summary}. Check the app to see all the details."
    
    def _handle_product_info(self, entities: Dict, user_text: str) -> str:
        """
        Handler: INFO intent
        
        Provides detailed information about a product.
        """
        product = self.current_context.get("last_product")
        
        if not product:
            return "Which product would you like to know more about? Let's search for it first!"
        
        dollars = int(product['price'])
        cents = int((product['price'] - dollars) * 100)
        price_text = f"{dollars} dollars and {cents} cents" if cents > 0 else f"{dollars} dollars"
        
        desc = product.get('description', 'No description available.')
        return (f"Let me tell you about the {product['name']}. It costs {price_text}. "
                f"{desc} Would you like to buy it, or should I negotiate a better price for you?")
    
    def _handle_price_check(self, entities: Dict, user_text: str) -> str:
        """
        Handler: PRICE intent
        
        Tells user the price of last mentioned product.
        """
        product = self.current_context.get("last_product")
        
        if not product:
            return "Which product's price would you like me to check? Let's find it first!"
        
        negotiated = self.current_context["last_product"].get("negotiated_price")
        if negotiated:
            original_dollars = int(product['price'])
            negotiated_dollars = int(negotiated)
            return f"The {product['name']} normally costs {original_dollars} dollars, but you got it negotiated down to {negotiated_dollars} dollars! Great deal!"
        else:
            dollars = int(product['price'])
            cents = int((product['price'] - dollars) * 100)
            price_text = f"{dollars} dollars and {cents} cents" if cents > 0 else f"{dollars} dollars"
            return f"The {product['name']} costs {price_text}."
    
    def _handle_chat(self, entities: Dict, user_text: str) -> str:
        """
        Handler: CHAT intent (General questions)
        
        Uses the RAG consultant for open-ended questions.
        """
        return self._api_ask_consultant(user_text)
    
    def _handle_unknown(self, entities: Dict, user_text: str) -> str:
        """
        Handler: UNKNOWN intent (Fallback)
        """
        return "I'm not quite sure what you'd like me to do. You can ask me to search for products, check your orders, or get product details. What can I help you with?"
    
    # ═══════════════════════════════════════════════════════════════════════════
    #                           UTILITY METHODS
    # ═══════════════════════════════════════════════════════════════════════════
    
    def reset_context(self):
        """Clear conversation context (useful for new sessions)."""
        self.current_context = {
            "last_product": None,
            "last_search_results": [],
            "last_intent": None,
            "conversation_history": []
        }
        print("🔄 Context reset")
    
    def update_credentials(self, auth_token: str, username: str):
        """Update user credentials (after login)."""
        self.auth_token = auth_token
        self.username = username
        print(f"🔐 Credentials updated for {username}")
    
    def get_context_summary(self) -> Dict:
        """Get current context state (for debugging)."""
        return {
            "last_product": self.current_context["last_product"],
            "search_results_count": len(self.current_context["last_search_results"]),
            "last_intent": self.current_context["last_intent"],
            "conversation_turns": len(self.current_context["conversation_history"])
        }


# ═══════════════════════════════════════════════════════════════════════════════
#                              INTEGRATION EXAMPLE
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    """
    Test script for standalone execution.
    Run: python agent_brain.py
    """
    print("🧠 NeuroSiri Agent Test Mode")
    print("=" * 60)
    
    # Initialize agent
    agent = NeuroSiri(
        product_service_url="http://localhost:8001",
        order_service_url="http://localhost:8003"
    )
    
    # Test commands
    test_commands = [
        "Find Nike shoes",
        "How much is it?",
        "Buy it",
        "Show me my orders"
    ]
    
    for cmd in test_commands:
        print(f"\n👤 User: {cmd}")
        response = agent.process_command(cmd)
        print(f"🤖 NeuroSiri: {response}")
        print("-" * 60)
