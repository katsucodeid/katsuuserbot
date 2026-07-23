#
import asyncio
import time
import logging
from datetime import datetime, timedelta

from pyrogram.types import InlineKeyboardMarkup
from PyroUbot import *

# Set up logger for tracking expiry operations
expiry_logger = logging.getLogger('expiry_operations')
expiry_logger.setLevel(logging.INFO)

# In-memory cache to track processing
_processing_users = set()
_last_error_time = {}

async def send_expiry_reminder(user_id, exp_date, comparison_time):
    """Send one-time renewal reminders before a subscription expires."""
    for days_left in (7, 3, 1):
        reminder_key = f"EXP_REMINDER_H{days_left}"
        already_sent = await get_vars(user_id, reminder_key, "owner_reminders")
        if already_sent:
            continue
        window_start = comparison_time + timedelta(days=days_left - 1)
        window_end = comparison_time + timedelta(days=days_left)
        if window_start < exp_date <= window_end:
            try:
                await bot.send_message(
                    user_id,
                    "<blockquote><b>⏰ Reminder Premium</b>\n\n"
                    f"Masa aktif userbot kamu akan berakhir sekitar <b>{days_left} hari lagi</b>.\n"
                    "Silakan perpanjang agar sesi userbot tidak otomatis dihapus.</blockquote>",
                    reply_markup=InlineKeyboardMarkup(BTN.EXP_UBOT()),
                )
                await set_vars(user_id, reminder_key, "sent", "owner_reminders")
            except Exception as error:
                print(f"[ERROR] - {user_id} - Failed to send H-{days_left} reminder: {str(error)}")
            break


async def expiredUserbots():
    """
    Checks for expired userbots and handles them gracefully.
    Improved with better error handling, rate limiting, and batching.
    """
    # Timeout between full scan cycles (5 minutes)
    SCAN_INTERVAL = 300
    
    # Maximum time to process a single user (to prevent hanging)
    MAX_USER_PROCESS_TIME = 30
    
    print("[INFO] Starting expired userbot monitoring service")
    
    while True:
        try:
            # Process users in smaller batches
            active_ubots = list(ubot._ubot)
            batch_size = min(5, len(active_ubots))
            
            print(f"[INFO] Checking expiry status for {len(active_ubots)} userbots")
            
            # Process each userbot in batches
            for i in range(0, len(active_ubots), batch_size):
                batch = active_ubots[i:i+batch_size]
                
                for X in batch:
                    if not X or not hasattr(X, 'me') or not hasattr(X.me, 'id'):
                        continue
                        
                    user_id = X.me.id
                    
                    # Skip if already being processed (prevents double processing on error)
                    if user_id in _processing_users:
                        continue
                    
                    # Rate limit error messages (300 seconds)
                    now = time.time()
                    if user_id in _last_error_time and now - _last_error_time.get(user_id, 0) < 300:
                        continue
                    
                    try:
                        _processing_users.add(user_id)
                        
                        # Use a timeout to prevent hanging on a single user
                        async def process_user():
                            try:
                                if await is_unlimited_expired(user_id):
                                    return

                                exp_date = await get_expired_date(user_id)
                                
                                # Force cleanup if expiry is missing
                                if not exp_date:
                                    print(f"[INFO] - {user_id} - NO EXPIRY DATE, CLEANUP TRIGGERED")
                                    await process_expired_user(X, user_id)
                                    return
                                
                                comparison_time = (
                                    datetime.now(exp_date.tzinfo)
                                    if getattr(exp_date, "tzinfo", None)
                                    else datetime.now()
                                )

                                await send_expiry_reminder(user_id, exp_date, comparison_time)

                                # Expire immediately once date/time has passed
                                if exp_date <= comparison_time:
                                    print(f"[INFO] - {user_id} - EXPIRY DETECTED ({exp_date})")

                                    # Process expiry in sequence with individual error handling
                                    await process_expired_user(X, user_id)
                            except Exception as e:
                                _last_error_time[user_id] = now
                                print(f"[ERROR] - {user_id} - Failed to check expiry: {str(e)}")
                        
                        try:
                            # Run with timeout
                            await asyncio.wait_for(process_user(), timeout=MAX_USER_PROCESS_TIME)
                        except asyncio.TimeoutError:
                            _last_error_time[user_id] = now
                            print(f"[ERROR] - {user_id} - Processing timed out after {MAX_USER_PROCESS_TIME}s")
                    
                    finally:
                        # Always remove from processing set
                        if user_id in _processing_users:
                            _processing_users.remove(user_id)
                
                # Add small delay between batches to reduce server load
                if i + batch_size < len(active_ubots):
                    await asyncio.sleep(2)
            
            # Wait before next full scan
            print(f"[INFO] Completed expiry check, next scan in {SCAN_INTERVAL // 60} minutes")
            await asyncio.sleep(SCAN_INTERVAL)
            
        except Exception as e:
            print(f"[CRITICAL] Error in expiredUserbots main loop: {str(e)}")
            
            # Print traceback but don't exit the loop
            import traceback
            traceback.print_exc()
            
            # Wait before retrying to avoid rapid error loops
            await asyncio.sleep(60)

async def process_expired_user(client, user_id):
    """Process a single expired user with comprehensive error handling"""
    steps_completed = []
    
    try:
        # Step 1: Unblock the bot
        try:
            await client.unblock_user(bot.me.username)
            steps_completed.append("unblock")
        except Exception as e:
            print(f"[ERROR] - {user_id} - Failed to unblock bot: {str(e)}")
        
        # Step 2: Remove user from database
        try:
            await remove_ubot(user_id)
            steps_completed.append("remove_db")
        except Exception as e:
            print(f"[ERROR] - {user_id} - Failed to remove from database: {str(e)}")
        
        # Step 3: Remove variables
        try:
            await remove_all_vars(user_id)
            steps_completed.append("remove_vars")
        except Exception as e:
            print(f"[ERROR] - {user_id} - Failed to remove variables: {str(e)}")
        
        # Step 4: Remove expiry date
        try:
            await rem_expired_date(user_id)
            steps_completed.append("remove_expiry")
        except Exception as e:
            print(f"[ERROR] - {user_id} - Failed to remove expiry data: {str(e)}")
        
        # Step 5: Remove from memory lists (non-critical)
        try:
            if user_id in ubot._get_my_id:
                ubot._get_my_id.remove(user_id)
            steps_completed.append("remove_id")
        except Exception:
            pass
        
        try:
            if client in ubot._ubot:
                ubot._ubot.remove(client)
            steps_completed.append("remove_client")
        except Exception:
            pass
        
        # Step 6: Log out client
        try:
            await client.log_out()
            steps_completed.append("logout")
        except Exception as e:
            print(f"[ERROR] - {user_id} - Failed to log out: {str(e)}")
        
        # Step 7: Send notification (non-critical)
        try:
            await bot.send_message(
                user_id,
                MSG.EXP_MSG_UBOT(client),
                reply_markup=InlineKeyboardMarkup(BTN.EXP_UBOT()),
            )
            steps_completed.append("notify")
        except Exception as e:
            print(f"[ERROR] - {user_id} - Failed to send notification: {str(e)}")
        
        # Final confirmation
        print(f"[INFO] - {user_id} - EXPIRED END - Steps completed: {', '.join(steps_completed)}")
        
    except Exception as e:
        print(f"[CRITICAL] - {user_id} - Failed to process expiry: {str(e)}")
        # Don't re-raise to prevent loop disruption
