from selenium import webdriver
from selenium.webdriver.common.by import By
from urllib.parse import quote_plus
import time
import os

title = "Walmart Scraper"
query = "laptop"
search_url = "https://www.walmart.com/search/?query={query}"
