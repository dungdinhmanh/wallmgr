"""
Image provider for efficient thumbnail loading in QML
"""

import os
from pathlib import Path
from urllib.parse import unquote
from PySide6.QtCore import QSize
from PySide6.QtGui import QImage
from PySide6.QtQuick import QQuickImageProvider


class WallmgrImageProvider(QQuickImageProvider):
    """Custom image provider for wallmgr thumbnails"""
    
    def __init__(self, thumbnail_generator):
        """
        Initialize the image provider
        
        Args:
            thumbnail_generator: ThumbnailGenerator instance
        """
        super().__init__(QQuickImageProvider.Image, QQuickImageProvider.ForceAsynchronousImageLoading)
        self.thumbnail_gen = thumbnail_generator
        self._placeholder = None
    
    def requestImage(self, id: str, size: QSize, requestedSize: QSize) -> QImage:
        """
        Request an image from the provider
        
        Args:
            id: Image identifier (file path)
            size: Output size parameter
            requestedSize: Requested size from QML
            
        Returns:
            QImage: Thumbnail image or placeholder
        """
        # Decode the id (QML passes URL-encoded paths)
        image_path = unquote(id).replace("file://", "")
        
        # Check if source file exists
        if not os.path.exists(image_path):
            return self._get_placeholder()
        
        # Get cached thumbnail path
        thumbnail_path = self.thumbnail_gen.getThumbnailPath(image_path)
        
        if os.path.exists(thumbnail_path):
            # Cache hit - load thumbnail
            thumbnail = QImage(thumbnail_path)
            if not thumbnail.isNull():
                if size:
                    size.setWidth(thumbnail.width())
                    size.setHeight(thumbnail.height())
                return thumbnail
        
        # Cache miss - generate thumbnail asynchronously
        # The thumbnail will be available on next request
        self.thumbnail_gen.generateThumbnail(image_path)
        
        # Return placeholder for now
        return self._get_placeholder()
    
    def _get_placeholder(self) -> QImage:
        """
        Get a placeholder image for loading state
        
        Returns:
            QImage: Gray placeholder image
        """
        if self._placeholder is None:
            # Create a simple gray placeholder
            self._placeholder = QImage(256, 256, QImage.Format_RGB888)
            self._placeholder.fill(0xf0f0f0)  # Light gray
        
        return self._placeholder
