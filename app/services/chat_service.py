import asyncpg
import asyncio
from datetime import datetime, timezone, timedelta
from typing import List, Dict, Any
from app.graph.builder import graph_app
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from app.utils.logger import get_logger
import json

logger = get_logger(__name__)

class ChatService:
    def __init__(self, db: asyncpg.Pool):
        self.db = db

    async def get_user_profile(self, clerk_id: str) -> dict:
        try:
            row = await self.db.fetchrow("SELECT * FROM users WHERE clerk_id = $1 LIMIT 1;", clerk_id)
            return dict(row) if row else {}
        except Exception as e:
            logger.error(f"Error fetching user profile: {e}")
            return {}

    async def get_chat_history(self, clerk_id: str, limit: int = 20) -> List[dict]:
        try:
            rows = await self.db.fetch(
                "SELECT * FROM chat_messages WHERE clerk_id = $1 ORDER BY created_at DESC LIMIT $2;",
                clerk_id, limit
            )
            return [dict(r) for r in rows][::-1] if rows else []
        except Exception as e:
            logger.error(f"Error fetching chat history: {e}")
            return []

    async def get_today_log(self, clerk_id: str, date_str: str) -> dict:
        try:
            user = await self.get_user_profile(clerk_id)
            if not user:
                return {}
            
            target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            
            row = await self.db.fetchrow(
                "SELECT * FROM daily_logs WHERE user_id = $1 AND log_date = $2 LIMIT 1;",
                user["id"], target_date
            )
            return dict(row) if row else {}
        except Exception as e:
            logger.error(f"Error fetching today log: {e}")
            return {}

    async def get_historical_logs(self, clerk_id: str, date_str: str, days: int = 5) -> List[dict]:
        try:
            user = await self.get_user_profile(clerk_id)
            if not user:
                return []
            
            end_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            start_date = end_date - timedelta(days=days)
            
            rows = await self.db.fetch(
                "SELECT * FROM daily_logs WHERE user_id = $1 AND log_date >= $2 AND log_date < $3 ORDER BY log_date DESC;",
                user["id"], start_date, end_date
            )
            return [dict(r) for r in rows] if rows else []
        except Exception as e:
            logger.error(f"Error fetching historical logs: {e}")
            return []

    async def save_chat_message(self, user_id: str, clerk_id: str, role: str, content: str):
        try:
            await self.db.execute(
                "INSERT INTO chat_messages (user_id, clerk_id, role, content) VALUES ($1, $2, $3, $4);",
                user_id, clerk_id, role, content
            )
        except Exception as e:
            logger.error(f"Error saving chat message: {e}")

    async def update_daily_log(self, user_id: str, clerk_id: str, date_str: str, updates: dict):
        if not updates:
            return
            
        try:
            target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            
            row = await self.db.fetchrow(
                "SELECT id FROM daily_logs WHERE user_id = $1 AND log_date = $2 LIMIT 1;",
                user_id, target_date
            )
            
            if row:
                set_clauses = []
                values = []
                for i, (key, value) in enumerate(updates.items(), start=2):
                    set_clauses.append(f"{key} = ${i}")
                    values.append(value)
                
                set_query = ", ".join(set_clauses)
                query = f"UPDATE daily_logs SET {set_query} WHERE id = $1;"
                
                await self.db.execute(query, row["id"], *values)
            else:
                columns = ["user_id", "clerk_id", "log_date"] + list(updates.keys())
                placeholders = ", ".join([f"${i+1}" for i in range(len(columns))])
                values = [user_id, clerk_id, target_date] + list(updates.values())
                
                query = f"INSERT INTO daily_logs ({', '.join(columns)}) VALUES ({placeholders});"
                await self.db.execute(query, *values)
                
        except Exception as e:
            logger.error(f"Error updating daily log: {e}")

    async def process_message(self, clerk_id: str, message: str) -> str:
        user_profile = await self.get_user_profile(clerk_id)
        user_id = user_profile.get("id")
        
        if not user_id:
            return "Please create your user profile first before chatting."

        today_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        today_log = await self.get_today_log(clerk_id, today_date)
        historical_logs = await self.get_historical_logs(clerk_id, today_date)
        db_history = await self.get_chat_history(clerk_id)
        
        lc_messages = []
        for msg in db_history:
            if msg["role"] == "user":
                lc_messages.append(HumanMessage(content=msg["content"]))
            elif msg["role"] == "assistant":
                lc_messages.append(AIMessage(content=msg["content"]))
                
        lc_messages.append(HumanMessage(content=message))
        
        await self.save_chat_message(user_id, clerk_id, "user", message)
        
        initial_state = {
            "messages": lc_messages,
            "user_id": str(user_id),
            "clerk_id": clerk_id,
            "user_profile": user_profile,
            "today_log": today_log,
            "historical_logs": historical_logs
        }
        
        try:
            final_state = await asyncio.to_thread(graph_app.invoke, initial_state)
            
            extracted_updates = final_state.get("extracted_log_updates")
            if extracted_updates:
                await self.update_daily_log(user_id, clerk_id, today_date, extracted_updates)
                
            final_response = final_state.get("final_response", "I'm sorry, I couldn't process that.")
            
            await self.save_chat_message(user_id, clerk_id, "assistant", final_response)
            
            return final_response
            
        except Exception as e:
            logger.error(f"Graph execution failed: {e}")
            return "There was an error processing your request. Please try again."
