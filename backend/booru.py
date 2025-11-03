"""
Booru API client for multiple image boards
"""

import requests
from typing import List, Dict, Optional
from PySide6.QtCore import QObject, Signal, Slot, QThread


class BooruProvider:
    """Booru provider configuration"""
    
    PROVIDERS = {
        'yandere': {
            'name': 'yande.re',
            'description': 'All-rounder | Good quality, decent quantity',
            'api_url': 'https://yande.re/post.json',
            'tag_url': 'https://yande.re/tag.json'
        },
        'konachan': {
            'name': 'Konachan',
            'description': 'For desktop wallpapers | Good quality',
            'api_url': 'https://konachan.com/post.json',
            'tag_url': 'https://konachan.com/tag.json'
        },
        'zerochan': {
            'name': 'Zerochan',
            'description': 'Clean stuff | Excellent quality, no NSFW',
            'api_url': 'https://www.zerochan.net/',
            'tag_url': None
        },
        'danbooru': {
            'name': 'Danbooru',
            'description': 'The popular one | Best quantity, quality varies',
            'api_url': 'https://danbooru.donmai.us/posts.json',
            'tag_url': 'https://danbooru.donmai.us/tags.json'
        },
        'gelbooru': {
            'name': 'Gelbooru',
            'description': 'Large quantity | Quality varies wildly',
            'api_url': 'https://gelbooru.com/index.php',
            'tag_url': None
        },
        'waifuim': {
            'name': 'waifu.im',
            'description': 'Waifus only | Excellent quality, limited quantity',
            'api_url': 'https://api.waifu.im/search',
            'tag_url': 'https://api.waifu.im/tags'
        }
    }


class SearchThread(QThread):
    """Background thread for API requests"""
    
    resultReady = Signal(list)
    errorOccurred = Signal(str)
    
    def __init__(self, provider: str, tags: List[str], nsfw: bool, limit: int, page: int):
        super().__init__()
        self.provider = provider
        self.tags = tags
        self.nsfw = nsfw
        self.limit = limit
        self.page = page
    
    def run(self):
        """Execute API request"""
        try:
            provider_config = BooruProvider.PROVIDERS[self.provider]
            api_url = provider_config['api_url']
            
            # Build request parameters
            params = self._build_params(api_url)
            
            # Add headers to avoid 403/401 errors
            headers = {
                'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            }

            # Add referer for specific providers
            if self.provider == 'konachan':
                headers['Referer'] = 'https://konachan.com/'
            elif self.provider == 'gelbooru':
                headers['Referer'] = 'https://gelbooru.com/'
            elif self.provider == 'danbooru':
                headers['Referer'] = 'https://danbooru.donmai.us/'
            
            # Make request
            response = requests.get(api_url, params=params, headers=headers, timeout=30)
            response.raise_for_status()
            
            # Parse response (handle empty/invalid JSON)
            try:
                data = response.json()
            except ValueError:
                # Empty or invalid JSON
                self.errorOccurred.emit(f"{self.provider}: Invalid JSON response")
                return
            
            if not data:
                self.errorOccurred.emit(f"{self.provider}: No results")
                return
            
            # Parse response
            images = self._parse_response(data)
            self.resultReady.emit(images)
            
        except Exception as e:
            self.errorOccurred.emit(f"{self.provider}: {str(e)}")
    
    def _build_params(self, api_url: str) -> dict:
        """Build API request parameters"""
        params = {}
        
        if self.provider in ['yandere', 'konachan']:
            params['tags'] = ' '.join(self.tags)
            if not self.nsfw:
                params['tags'] += ' rating:safe'
            params['limit'] = self.limit
            params['page'] = self.page
        
        elif self.provider == 'danbooru':
            params['tags'] = ' '.join(self.tags)
            if not self.nsfw:
                params['tags'] += ' rating:safe'
            params['limit'] = self.limit
            params['page'] = self.page
        
        elif self.provider == 'gelbooru':
            params['page'] = 'dapi'
            params['s'] = 'post'
            params['q'] = 'index'
            params['json'] = '1'
            params['tags'] = ' '.join(self.tags)
            if not self.nsfw:
                params['tags'] += ' rating:general'
            params['limit'] = self.limit
            params['pid'] = self.page
        
        elif self.provider == 'waifuim':
            # waifu.im expects included_tags as multiple parameters
            if self.tags:
                params['included_tags'] = self.tags  # list for multiple params
            params['limit'] = min(self.limit, 30)
            # is_nsfw as boolean
            if self.nsfw:
                params['is_nsfw'] = True
        
        return params
    
    def _parse_response(self, data) -> List[Dict]:
        """Parse API response to unified format"""
        images = []
        
        if self.provider in ['yandere', 'konachan']:
            for item in data:
                images.append({
                    'id': str(item.get('id', '')),
                    'preview_url': item.get('preview_url', ''),
                    'sample_url': item.get('sample_url', item.get('file_url', '')),
                    'file_url': item.get('file_url', ''),
                    'source_url': item.get('source', ''),
                    'tags': item.get('tags', ''),
                    'rating': item.get('rating', 's'),
                    'width': item.get('width', 0),
                    'height': item.get('height', 0)
                })
        
        elif self.provider == 'danbooru':
            for item in data:
                # Danbooru CDN URLs need to be constructed properly
                preview_url = item.get('preview_file_url', '')
                if preview_url and not preview_url.startswith('http'):
                    preview_url = f"https://cdn.donmai.us{preview_url}"
                
                large_url = item.get('large_file_url', '') or item.get('file_url', '')
                if large_url and not large_url.startswith('http'):
                    large_url = f"https://cdn.donmai.us{large_url}"
                
                images.append({
                    'id': str(item.get('id', '')),
                    'preview_url': preview_url,
                    'sample_url': large_url,
                    'file_url': large_url,
                    'source_url': item.get('source', ''),
                    'tags': item.get('tag_string', ''),
                    'rating': item.get('rating', 's'),
                    'width': item.get('image_width', 0),
                    'height': item.get('image_height', 0)
                })
        
        elif self.provider == 'gelbooru':
            posts = data.get('post', [])
            for item in posts:
                images.append({
                    'id': str(item.get('id', '')),
                    'preview_url': item.get('preview_url', ''),
                    'sample_url': item.get('sample_url', item.get('file_url', '')),
                    'file_url': item.get('file_url', ''),
                    'source_url': item.get('source', ''),
                    'tags': item.get('tags', ''),
                    'rating': item.get('rating', 's'),
                    'width': item.get('width', 0),
                    'height': item.get('height', 0)
                })
        
        elif self.provider == 'waifuim':
            for item in data.get('images', []):
                images.append({
                    'id': str(item.get('image_id', '')),
                    'preview_url': item.get('url', ''),
                    'sample_url': item.get('url', ''),
                    'file_url': item.get('url', ''),
                    'source_url': item.get('source', ''),
                    'tags': ' '.join([tag.get('name', '') for tag in item.get('tags', [])]),
                    'rating': 'e' if item.get('is_nsfw') else 's',
                    'width': item.get('width', 0),
                    'height': item.get('height', 0)
                })
        
        return images


class BooruClient(QObject):
    """Booru API client"""
    
    searchCompleted = Signal(list)
    searchFailed = Signal(str)
    tagsCompleted = Signal(list)
    tagSuggestions = Signal(str, list)  # (query, suggestions)
    
    def __init__(self):
        super().__init__()
        self._current_thread = None
    
    @Slot(str, list, bool, int, int)
    def search(self, provider: str, tags: List[str], nsfw: bool, limit: int, page: int = 1):
        """Search for images"""
        # Cancel previous search
        if self._current_thread and self._current_thread.isRunning():
            self._current_thread.quit()
            self._current_thread.wait()
        
        # Start new search
        self._current_thread = SearchThread(provider, tags, nsfw, limit, page)
        self._current_thread.resultReady.connect(self.searchCompleted)
        self._current_thread.errorOccurred.connect(self.searchFailed)
        self._current_thread.start()
    
    @Slot(str, str)
    def triggerTagSearch(self, provider: str, query: str):
        """Trigger tag search with autocomplete (synchronous for now)"""
        if not query or len(query) < 2:
            self.tagSuggestions.emit(query, [])
            return

        # Run synchronously to avoid threading issues
        self._fetchTags(provider, query)
    
    def _fetchTags(self, provider: str, query: str):
        """Fetch tags from API (runs in thread)"""
        try:
            provider_config = BooruProvider.PROVIDERS.get(provider)
            if not provider_config or not provider_config.get('tag_url'):
                self.tagSuggestions.emit(query, [])
                return
            
            tag_url = provider_config['tag_url']
            headers = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}

            # Add referer
            if provider == 'konachan':
                headers['Referer'] = 'https://konachan.com/'
            elif provider == 'gelbooru':
                headers['Referer'] = 'https://gelbooru.com/'
            elif provider == 'danbooru':
                headers['Referer'] = 'https://danbooru.donmai.us/'
            elif provider == 'yandere':
                headers['Referer'] = 'https://yande.re/'
            
            if provider in ['yandere', 'konachan']:
                params = {'name': f'{query}*', 'order': 'count', 'limit': 10}
            elif provider == 'danbooru':
                tag_url = 'https://danbooru.donmai.us/autocomplete.json'
                params = {'search[query]': query, 'search[type]': 'tag', 'limit': 10}
            else:
                self.tagSuggestions.emit(query, [])
                return
            
            response = requests.get(tag_url, params=params, headers=headers, timeout=5)
            response.raise_for_status()
            
            data = response.json()
            suggestions = []
            
            if provider in ['yandere', 'konachan']:
                suggestions = [{'name': item.get('name', ''), 'count': item.get('count', 0)} 
                              for item in data[:10]]
            elif provider == 'danbooru':
                suggestions = [{'name': item.get('value', ''), 'count': item.get('post_count', 0)}
                              for item in data[:10]]
            
            self.tagSuggestions.emit(query, suggestions)
            
        except Exception as e:
            print(f"Tag search failed: {e}")
            self.tagSuggestions.emit(query, [])
    
    @Slot(result=list)
    def getProviderList(self) -> List[Dict[str, str]]:
        """Get list of available providers"""
        return [
            {'id': key, 'name': val['name'], 'description': val['description']}
            for key, val in BooruProvider.PROVIDERS.items()
        ]
