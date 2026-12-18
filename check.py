from bs4 import BeautifulSoup
from curl_cffi import requests
from typesafe_sdk import Choice, Noul, Score, TypeSafeClient
from urllib.parse import urljoin
import os
from dotenv import load_dotenv 


class Check:
    def __init__(self, api_key=''):
        self.api_key = api_key
        self.client = TypeSafeClient(api_key=api_key)
    def get_html(self,url):
        """
        Scrapes the webpage 
        """
        html = requests.get(url, impersonate="chrome")
        # f = open("raw.html", 'w')
        # f.write(html.text)
        html.raise_for_status()
        return html.text
    
    def check_single(self, url):
        """
        check a single URL
        """
        response = self.client.system_one(
                            state=url,
                            questions={
                                "url": Choice(
                                    instructions="is this url for terms and conditions page (which might contain rule about automation/scraping)?",
                                    criteria={
                                        "True": "Yes, it might be the one",
                                        "False": "No, it might not contains the terms and condtions",
                                    },
                                )
                            },
                        )
        resp = str(response.answers["url"].choice).strip().lower() == "true"
        return resp


    def check_url(self,portion):
        """
        check a batch of url, one by one [portion--->check_single()->True/False------->if True;return url]
        """
        for link in portion:
            resp= self.check_single(link)
            if resp:
                print(f"Found >> {link}")
                return link

    def get_batch(self, links):
        """
        turns a big list of links to small batches 
        """
        batch = 10
        size = len(links)
        n = 0
        
        # iterate backward from the end of the list down to 0
        for i in range(size, 0, -batch):
            n += 1
            start_idx = max(0, i - batch)
            portion = links[start_idx:i]
            
            print(f"Batch {n} >> length:{len(portion)}")
            print(portion)
            print("\n")
            yield portion


    def get_url(self, url, soup):
        """
        combines the other functions to find the required URL
        
        """
        links = [urljoin(url, link.get('href')) for link in soup.find_all('a') if link.get('href')]
        links = [link for link in links if not link.startswith(('javascript:', 'mailto:', 'tel:'))]
        print(links)
        for portion in self.get_batch(links):
            response = self.client.system_one(
                state="\n".join(portion),
                questions={
                    "URLs": Choice(   
                        instructions="Does this list of URLs contain the URL of the terms and conditions page (or a similar page that may contain terms about scraping, automation, copying articles, or AI use)?",
                        criteria={
                            "True": "Yes, it contains that URL.",
                            "False": "No, it does not contain that URL.",
                        },
                    )
                },
            )
            resp = str(response.answers["URLs"].choice).strip().lower() == "true"
            print("Contains URL: " + str(resp))
            if resp:
                term_url = self.check_url(portion)
                return term_url

    def jev_check(self, link):
        """
        checks the page data for scraping allow/disallow
        """
        main_html = self.get_html(link)
        link_soup = BeautifulSoup(main_html, 'html.parser')
        url = self.get_url(link, link_soup)
        if url is None:
            print("Could not find a terms-and-conditions URL.")
            return None
        page = self.get_html(url)
        page_soup = BeautifulSoup(page, 'html.parser')
        text = page_soup.get_text()
        # 
        # file = open("text.txt", 'w', encoding='utf-8')
        # file.write(text)
        # 
        response = self.client.system_one(
            state=text,
            questions={
                "Scrape": Choice(
                    instructions="Does this site allow to extract text (scraping)",
                    criteria={
                        "True": "Yes, it allows scraping or doesnt mentions about it",
                        "False": "It strictly says scraping is prohibited",
                    },
                )
            },
        )
        resp = str(response.answers["Scrape"].choice).strip().lower()=="true"
        return resp

    def check(self, url):
        final = self.jev_check(url)
        if final is None:
            print("Allows Scraping: undetermined")
        else:
            print(f"Allows Scraping: {final}")
if __name__ == "__main__":
    import os
    from dotenv import load_dotenv
    load_dotenv()
    API_KEY = os.getenv("TYPESAFE_API_KEY")
    if API_KEY is None:
        raise ValueError("TYPESAFE_API_KEY environment variable is not set")
    URL = "https://www.theguardian.com/international"
    checker = Check(api_key=API_KEY)
    #print(checker.check(URL))
    print(checker.check_single(URL))