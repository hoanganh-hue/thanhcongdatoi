"""
Enhanced AI Agent Authentication System
Hệ thống AI Agent nâng cao sử dụng Playwright và Computer Vision
"""

import asyncio
import json
import logging
import time
import base64
import io
import cv2
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List, Tuple
from flask import Blueprint, request, jsonify, render_template, redirect, url_for, session
from playwright.async_api import async_playwright, Browser, BrowserContext, Page
from PIL import Image, ImageDraw, ImageFont
import hashlib
import uuid

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

ai_agent_enhanced_bp = Blueprint('ai_agent_enhanced', __name__, url_prefix='/api/ai-auth')

class EnhancedBrowserAgent:
    """Enhanced AI Agent with Playwright and Computer Vision"""
    
    def __init__(self):
        self.playwright = None
        self.browser = None
        self.contexts = {}
        self.sessions = {}
        self.running = False
        
    async def initialize(self):
        """Initialize Playwright browser"""
        try:
            self.playwright = await async_playwright().start()
            self.browser = await self.playwright.chromium.launch(
                headless=True,  # Must be True for server environment
                args=[
                    '--no-sandbox',
                    '--disable-dev-shm-usage',
                    '--disable-gpu',
                    '--window-size=1920,1080',
                    '--disable-web-security',
                    '--disable-features=VizDisplayCompositor'
                ]
            )
            self.running = True
            logger.info("Enhanced AI Agent initialized successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize AI Agent: {e}")
            return False
    
    async def create_session(self, provider: str) -> str:
        """Create new authentication session"""
        try:
            session_id = f"{provider}_{uuid.uuid4().hex[:8]}"
            
            # Create new browser context
            context = await self.browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            )
            
            page = await context.new_page()
            
            self.contexts[session_id] = {
                'context': context,
                'page': page,
                'provider': provider,
                'created_at': datetime.now(),
                'state': 'initialized'
            }
            
            logger.info(f"Created session {session_id} for provider {provider}")
            return session_id
            
        except Exception as e:
            logger.error(f"Failed to create session: {e}")
            raise
    
    async def capture_screenshot(self, session_id: str) -> str:
        """Capture screenshot and return as base64"""
        try:
            if session_id not in self.contexts:
                raise ValueError("Session not found")
            
            page = self.contexts[session_id]['page']
            screenshot_bytes = await page.screenshot(full_page=True)
            
            # Convert to base64
            img_str = base64.b64encode(screenshot_bytes).decode()
            return img_str
            
        except Exception as e:
            logger.error(f"Failed to capture screenshot: {e}")
            return ""
    
    async def analyze_page_elements(self, session_id: str) -> Dict[str, Any]:
        """Analyze page elements using Playwright selectors"""
        try:
            if session_id not in self.contexts:
                raise ValueError("Session not found")
            
            page = self.contexts[session_id]['page']
            
            # Get page info
            page_info = {
                'url': page.url,
                'title': await page.title(),
                'screenshot': await self.capture_screenshot(session_id),
                'elements': [],
                'forms': [],
                'errors': [],
                'success_indicators': []
            }
            
            # Find input elements
            inputs = await page.query_selector_all('input')
            for inp in inputs:
                try:
                    element_info = {
                        'type': await inp.get_attribute('type') or 'text',
                        'name': await inp.get_attribute('name'),
                        'id': await inp.get_attribute('id'),
                        'placeholder': await inp.get_attribute('placeholder'),
                        'class': await inp.get_attribute('class'),
                        'visible': await inp.is_visible(),
                        'enabled': await inp.is_enabled()
                    }
                    page_info['elements'].append(element_info)
                except:
                    continue
            
            # Find buttons
            buttons = await page.query_selector_all('button, input[type="submit"], input[type="button"]')
            for btn in buttons:
                try:
                    element_info = {
                        'type': 'button',
                        'text': await btn.inner_text(),
                        'id': await btn.get_attribute('id'),
                        'class': await btn.get_attribute('class'),
                        'visible': await btn.is_visible(),
                        'enabled': await btn.is_enabled()
                    }
                    page_info['elements'].append(element_info)
                except:
                    continue
            
            # Check for error messages
            error_selectors = [
                '[role="alert"]',
                '.error', '.alert-danger', '.text-danger',
                '[data-testid*="error"]',
                '.Ekjuhf', '.LXRPh',  # Google-specific error classes
                '.error-message', '.alert'
            ]
            
            for selector in error_selectors:
                try:
                    errors = await page.query_selector_all(selector)
                    for error in errors:
                        if await error.is_visible():
                            text = await error.inner_text()
                            if text.strip():
                                page_info['errors'].append(text.strip())
                except:
                    continue
            
            # Check for success indicators
            success_selectors = [
                '.success', '.alert-success', '.text-success',
                '[data-testid*="success"]',
                '.checkmark', '.verified'
            ]
            
            for selector in success_selectors:
                try:
                    elements = await page.query_selector_all(selector)
                    for element in elements:
                        if await element.is_visible():
                            text = await element.inner_text()
                            if text.strip():
                                page_info['success_indicators'].append(text.strip())
                except:
                    continue
            
            return page_info
            
        except Exception as e:
            logger.error(f"Failed to analyze page elements: {e}")
            return {'error': str(e)}
    
    async def detect_form_fields(self, session_id: str) -> Dict[str, Any]:
        """Detect and classify form fields using AI"""
        try:
            page_info = await self.analyze_page_elements(session_id)
            
            form_fields = {
                'email': [],
                'password': [],
                'username': [],
                'submit': [],
                'other': []
            }
            
            for element in page_info.get('elements', []):
                if not element.get('visible', False):
                    continue
                
                element_type = element.get('type', '').lower()
                element_name = (element.get('name') or '').lower()
                element_id = (element.get('id') or '').lower()
                element_placeholder = (element.get('placeholder') or '').lower()
                element_class = (element.get('class') or '').lower()
                
                # Classify email fields
                if (element_type == 'email' or 
                    'email' in element_name or 'email' in element_id or 
                    'email' in element_placeholder or 'mail' in element_placeholder):
                    form_fields['email'].append(element)
                
                # Classify password fields
                elif (element_type == 'password' or 
                      'password' in element_name or 'password' in element_id or
                      'password' in element_placeholder or 'passwd' in element_name):
                    form_fields['password'].append(element)
                
                # Classify username fields
                elif ('username' in element_name or 'username' in element_id or
                      'user' in element_name or 'login' in element_name):
                    form_fields['username'].append(element)
                
                # Classify submit buttons
                elif (element_type == 'button' and 
                      ('sign in' in element.get('text', '').lower() or
                       'login' in element.get('text', '').lower() or
                       'submit' in element.get('text', '').lower() or
                       'continue' in element.get('text', '').lower())):
                    form_fields['submit'].append(element)
                
                else:
                    form_fields['other'].append(element)
            
            return form_fields
            
        except Exception as e:
            logger.error(f"Failed to detect form fields: {e}")
            return {}
    
    async def google_auth_flow(self, session_id: str, email: str = None, password: str = None) -> Dict[str, Any]:
        """Enhanced Google authentication flow"""
        try:
            if session_id not in self.contexts:
                raise ValueError("Session not found")
            
            page = self.contexts[session_id]['page']
            logger.info(f"Starting Google auth flow for session {session_id}")
            
            # Navigate to Google sign-in
            await page.goto('https://accounts.google.com/signin', wait_until='networkidle')
            await page.wait_for_timeout(2000)
            
            # Capture initial state
            initial_state = await self.analyze_page_elements(session_id)
            
            if email and password:
                # Detect form fields
                form_fields = await self.detect_form_fields(session_id)
                
                # Fill email
                email_fields = form_fields.get('email', [])
                if not email_fields:
                    # Fallback to common selectors
                    email_selector = '#identifierId'
                    await page.wait_for_selector(email_selector, timeout=10000)
                    await page.fill(email_selector, email)
                else:
                    # Use detected email field
                    email_field_id = email_fields[0].get('id')
                    if email_field_id:
                        await page.fill(f'#{email_field_id}', email)
                
                # Click Next
                await page.click('#identifierNext')
                await page.wait_for_timeout(3000)
                
                # Wait for password field
                password_selector = 'input[name="password"]'
                await page.wait_for_selector(password_selector, timeout=10000)
                await page.fill(password_selector, password)
                
                # Click Sign In
                await page.click('#passwordNext')
                await page.wait_for_timeout(5000)
            
            # Capture final state
            final_state = await self.analyze_page_elements(session_id)
            
            # Update session state
            self.contexts[session_id]['state'] = 'completed'
            
            return {
                'success': True,
                'initial_state': initial_state,
                'final_state': final_state,
                'current_url': page.url,
                'session_id': session_id
            }
            
        except Exception as e:
            logger.error(f"Google auth flow failed: {e}")
            self.contexts[session_id]['state'] = 'error'
            return {
                'success': False,
                'error': str(e),
                'current_state': await self.analyze_page_elements(session_id)
            }
    
    async def apple_auth_flow(self, session_id: str, email: str = None, password: str = None) -> Dict[str, Any]:
        """Enhanced Apple ID authentication flow"""
        try:
            if session_id not in self.contexts:
                raise ValueError("Session not found")
            
            page = self.contexts[session_id]['page']
            logger.info(f"Starting Apple auth flow for session {session_id}")
            
            # Navigate to Apple ID sign-in
            await page.goto('https://appleid.apple.com/sign-in', wait_until='networkidle')
            await page.wait_for_timeout(2000)
            
            # Capture initial state
            initial_state = await self.analyze_page_elements(session_id)
            
            if email and password:
                # Fill email
                await page.wait_for_selector('#account_name_text_field', timeout=10000)
                await page.fill('#account_name_text_field', email)
                
                # Fill password
                await page.fill('#password_text_field', password)
                
                # Click Sign In
                await page.click('#sign-in')
                await page.wait_for_timeout(5000)
            
            # Capture final state
            final_state = await self.analyze_page_elements(session_id)
            
            # Update session state
            self.contexts[session_id]['state'] = 'completed'
            
            return {
                'success': True,
                'initial_state': initial_state,
                'final_state': final_state,
                'current_url': page.url,
                'session_id': session_id
            }
            
        except Exception as e:
            logger.error(f"Apple auth flow failed: {e}")
            self.contexts[session_id]['state'] = 'error'
            return {
                'success': False,
                'error': str(e),
                'current_state': await self.analyze_page_elements(session_id)
            }
    
    async def email_auth_flow(self, session_id: str, email: str = None, password: str = None) -> Dict[str, Any]:
        """Enhanced email authentication flow (Gmail)"""
        try:
            if session_id not in self.contexts:
                raise ValueError("Session not found")
            
            page = self.contexts[session_id]['page']
            logger.info(f"Starting Email auth flow for session {session_id}")
            
            # Navigate to Gmail
            await page.goto('https://mail.google.com', wait_until='networkidle')
            await page.wait_for_timeout(3000)
            
            # Check if redirected to sign-in
            if 'accounts.google.com' in page.url:
                return await self.google_auth_flow(session_id, email, password)
            
            # Capture states
            initial_state = await self.analyze_page_elements(session_id)
            final_state = initial_state  # If already logged in
            
            # Update session state
            self.contexts[session_id]['state'] = 'completed'
            
            return {
                'success': True,
                'initial_state': initial_state,
                'final_state': final_state,
                'current_url': page.url,
                'session_id': session_id
            }
            
        except Exception as e:
            logger.error(f"Email auth flow failed: {e}")
            self.contexts[session_id]['state'] = 'error'
            return {
                'success': False,
                'error': str(e),
                'current_state': await self.analyze_page_elements(session_id)
            }
    
    async def cleanup_session(self, session_id: str):
        """Clean up session resources"""
        try:
            if session_id in self.contexts:
                context_info = self.contexts[session_id]
                await context_info['context'].close()
                del self.contexts[session_id]
                logger.info(f"Cleaned up session {session_id}")
        except Exception as e:
            logger.error(f"Failed to cleanup session {session_id}: {e}")
    
    async def cleanup_all(self):
        """Clean up all resources"""
        try:
            for session_id in list(self.contexts.keys()):
                await self.cleanup_session(session_id)
            
            if self.browser:
                await self.browser.close()
            
            if self.playwright:
                await self.playwright.stop()
            
            self.running = False
            logger.info("Enhanced AI Agent cleanup completed")
        except Exception as e:
            logger.error(f"Failed to cleanup AI Agent: {e}")

# Global enhanced agent instance
enhanced_agent = EnhancedBrowserAgent()

# Async wrapper functions for Flask routes
def run_async(coro):
    """Run async function in sync context"""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()

@ai_agent_enhanced_bp.route('/initialize', methods=['POST'])
def initialize_agent():
    """Initialize the enhanced AI agent"""
    try:
        success = run_async(enhanced_agent.initialize())
        if success:
            return jsonify({'success': True, 'message': 'Enhanced AI Agent initialized'})
        else:
            return jsonify({'success': False, 'error': 'Failed to initialize'}), 500
    except Exception as e:
        logger.error(f"Initialize error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@ai_agent_enhanced_bp.route('/google-auth', methods=['POST'])
def enhanced_google_auth():
    """Enhanced Google authentication endpoint"""
    try:
        data = request.get_json()
        
        # Create session
        session_id = run_async(enhanced_agent.create_session('google'))
        
        # Get credentials
        email = data.get('email')
        password = data.get('password')
        
        # Execute auth flow
        result = run_async(enhanced_agent.google_auth_flow(session_id, email, password))
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Enhanced Google auth error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@ai_agent_enhanced_bp.route('/apple-auth', methods=['POST'])
def enhanced_apple_auth():
    """Enhanced Apple authentication endpoint"""
    try:
        data = request.get_json()
        
        # Create session
        session_id = run_async(enhanced_agent.create_session('apple'))
        
        # Get credentials
        email = data.get('email')
        password = data.get('password')
        
        # Execute auth flow
        result = run_async(enhanced_agent.apple_auth_flow(session_id, email, password))
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Enhanced Apple auth error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@ai_agent_enhanced_bp.route('/email-auth', methods=['POST'])
def enhanced_email_auth():
    """Enhanced email authentication endpoint"""
    try:
        data = request.get_json()
        
        # Create session
        session_id = run_async(enhanced_agent.create_session('email'))
        
        # Get credentials
        email = data.get('email')
        password = data.get('password')
        
        # Execute auth flow
        result = run_async(enhanced_agent.email_auth_flow(session_id, email, password))
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Enhanced Email auth error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@ai_agent_enhanced_bp.route('/session/<session_id>/screenshot')
def get_session_screenshot(session_id):
    """Get current screenshot for session"""
    try:
        screenshot = run_async(enhanced_agent.capture_screenshot(session_id))
        return jsonify({'success': True, 'screenshot': screenshot})
    except Exception as e:
        logger.error(f"Screenshot error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@ai_agent_enhanced_bp.route('/session/<session_id>/analyze')
def analyze_session(session_id):
    """Analyze current page for session"""
    try:
        analysis = run_async(enhanced_agent.analyze_page_elements(session_id))
        return jsonify({'success': True, 'analysis': analysis})
    except Exception as e:
        logger.error(f"Analysis error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@ai_agent_enhanced_bp.route('/session/<session_id>/cleanup', methods=['DELETE'])
def cleanup_session(session_id):
    """Clean up specific session"""
    try:
        run_async(enhanced_agent.cleanup_session(session_id))
        return jsonify({'success': True, 'message': 'Session cleaned up'})
    except Exception as e:
        logger.error(f"Cleanup error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@ai_agent_enhanced_bp.route('/cleanup-all', methods=['DELETE'])
def cleanup_all():
    """Clean up all sessions and resources"""
    try:
        run_async(enhanced_agent.cleanup_all())
        return jsonify({'success': True, 'message': 'All resources cleaned up'})
    except Exception as e:
        logger.error(f"Cleanup all error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@ai_agent_enhanced_bp.route('/status')
def agent_status():
    """Get agent status"""
    try:
        return jsonify({
            'success': True,
            'running': enhanced_agent.running,
            'active_sessions': len(enhanced_agent.contexts),
            'sessions': list(enhanced_agent.contexts.keys())
        })
    except Exception as e:
        logger.error(f"Status error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

