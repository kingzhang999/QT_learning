import requests
from bs4 import BeautifulSoup
import os
import re

class WholeNovelDownloadTask:
    def __init__(self, root_page_url):
        self.root_page_url = root_page_url
