import os

class search():
    def __init__(self, request):
        self.sections = ["Title", "Abstract", "Introduction"] #"Introduction" is really the main body of the text, it's just that the word "Introduction" is typically used just before the main body of the text
        self.section_weights = [3,2,1] #A keyword found in the title is probably more representative of the text than one found in the abstract or the main body, so we use weights to make the title more important
#       self.consecution_weights ? Might want to figure out a way to make two keywords following each other worth more than two keywords far apart in the text 
        self.request = request.lower() #To avoid capitalisation becoming an issue
    
    def find(self, doc, text):
        for i in range(len(doc)):
            if doc[i:i+len(text)] == f"{text}":
                return (i,i+len(text)) #This will be used to locate where a section ends and another begins. Ex : The title ends with the "A" in "Abstract:" but the abstract itself only begins after the ":"
                
    def find_sections(self, text):
        #In this section, we make a dictionary where we store the indices of where each section begins
        sections = {}
        for section in self.sections:
            sections[section] = ''
        for section in sections.keys():
            sections[section] = self.find(text, f"{section}:")
        #Now we use those indices to sort the text itself into sections
        values = list(sections.values())
        keys = list(sections.keys())
        for i in range(len(values)):
            if i<len(values)-1:
                section_text = text[values[i][1]:values[i+1][0]]
                sections[keys[i]] = section_text
            else:
                section_text = text[values[i][1]:]
                sections[keys[i]] = section_text
        return sections
                
    def retrieve_sections(self, file):
        #But obviously to do that we need to first actually retrieve the text from a file, which is what we're doing here
        with open(file, "r", encoding = "utf-8") as f:
            text = f.read()
            sections = self.find_sections(text)
        return sections

    def count(self, sections):
        #Here we count the number of occurences of the keywords according to section
        breakdown = {}
        tokens = self.request.split()
        for section in self.sections:
            count = 0
            for word in sections[section].split():
                if word.lower() in tokens:
                    count+=1
            breakdown[section] = count
        return breakdown

    def calc_score(self, breakdown):
        #This formula is a simple scoring system : multiply the number of occurences in each section by the weight we've assigned that section, then sum all the sections together
        return float(sum(w*c for w,c in zip(self.section_weights, list(breakdown.values()))))

    def article_score(self, file):
        sections = self.retrieve_sections(file)
        return s.calc_score(s.count(sections))

    def open_files(self):
        #Here we apply the above code to each article in our folder individually.
        scores = {}
        path = os.path.join(os.sep, os.getcwd(),"Articles")
        for file in os.listdir(path):
            if os.path.isfile(f"{path}{os.sep}{file}") == True:
                scores[file] = self.article_score(f"{path}{os.sep}{file}")
        return scores

    def order(self, scores):
        #Now we order the articles according to their score and return
        ranked = sorted(scores, key=lambda article : scores[article], reverse=True)
        for article in ranked:
            print(article, scores[article])
        return ranked

s = search("intelligence artificial")
s.order(s.open_files())
""" Returns :
Distinct Perspectives on Artificial Intelligence in Education #3.txt 22.0
Distinct Perspectives on Artificial Intelligence in Education #38.txt 22.0
Distinct Perspectives on Artificial Intelligence in Education #43.txt 22.0
Distinct Perspectives on Artificial Intelligence in Education #59.txt 22.0
Distinct Perspectives on Artificial Intelligence in Education #69.txt 22.0
Distinct Perspectives on Artificial Intelligence in Education #7.txt 22.0
Distinct Perspectives on Artificial Intelligence in Education #80.txt 22.0
Distinct Perspectives on Artificial Intelligence in Education #83.txt 22.0
Distinct Perspectives on Artificial Intelligence in Education #85.txt 22.0
Distinct Perspectives on Artificial Intelligence in Education #88.txt 22.0
Distinct Perspectives on Blockchain in Public Administration #1.txt 0.0
Distinct Perspectives on Blockchain in Public Administration #11.txt 0.0
Distinct Perspectives on Blockchain in Public Administration #13.txt 0.0
Distinct Perspectives on Blockchain in Public Administration #25.txt 0.0
Distinct Perspectives on Blockchain in Public Administration #28.txt 0.0
Distinct Perspectives on Blockchain in Public Administration #32.txt 0.0
Distinct Perspectives on Blockchain in Public Administration #34.txt 0.0
Distinct Perspectives on Blockchain in Public Administration #47.txt 0.0
Distinct Perspectives on Blockchain in Public Administration #50.txt 0.0
Distinct Perspectives on Blockchain in Public Administration #62.txt 0.0
Distinct Perspectives on Blockchain in Public Administration #63.txt 0.0
Distinct Perspectives on Blockchain in Public Administration #65.txt 0.0
Distinct Perspectives on Blockchain in Public Administration #87.txt 0.0
Distinct Perspectives on Climate Change Adaptation Strategies #12.txt 0.0
Distinct Perspectives on Climate Change Adaptation Strategies #22.txt 0.0
Distinct Perspectives on Climate Change Adaptation Strategies #46.txt 0.0
Distinct Perspectives on Climate Change Adaptation Strategies #82.txt 0.0
Distinct Perspectives on Climate Change Adaptation Strategies #89.txt 0.0
Distinct Perspectives on Climate Change Adaptation Strategies #91.txt 0.0
Distinct Perspectives on Climate Change Adaptation Strategies #93.txt 0.0
Distinct Perspectives on Climate Change Adaptation Strategies #97.txt 0.0
Distinct Perspectives on Digital Privacy in the 21st Century #21.txt 0.0
Distinct Perspectives on Digital Privacy in the 21st Century #24.txt 0.0
Distinct Perspectives on Digital Privacy in the 21st Century #33.txt 0.0
Distinct Perspectives on Digital Privacy in the 21st Century #42.txt 0.0
Distinct Perspectives on Digital Privacy in the 21st Century #48.txt 0.0
Distinct Perspectives on Digital Privacy in the 21st Century #54.txt 0.0
Distinct Perspectives on Digital Privacy in the 21st Century #78.txt 0.0
Distinct Perspectives on Digital Privacy in the 21st Century #92.txt 0.0
Distinct Perspectives on Digital Privacy in the 21st Century #96.txt 0.0
Distinct Perspectives on Ethics of Autonomous Systems #14.txt 0.0
Distinct Perspectives on Ethics of Autonomous Systems #16.txt 0.0
Distinct Perspectives on Ethics of Autonomous Systems #20.txt 0.0
Distinct Perspectives on Ethics of Autonomous Systems #5.txt 0.0
Distinct Perspectives on Ethics of Autonomous Systems #51.txt 0.0
Distinct Perspectives on Ethics of Autonomous Systems #53.txt 0.0
Distinct Perspectives on Ethics of Autonomous Systems #57.txt 0.0
Distinct Perspectives on Ethics of Autonomous Systems #71.txt 0.0
Distinct Perspectives on Ethics of Autonomous Systems #94.txt 0.0
Distinct Perspectives on Ethics of Autonomous Systems #95.txt 0.0
Distinct Perspectives on Neuroscience of Learning #35.txt 0.0
Distinct Perspectives on Neuroscience of Learning #39.txt 0.0
Distinct Perspectives on Neuroscience of Learning #52.txt 0.0
Distinct Perspectives on Neuroscience of Learning #56.txt 0.0
Distinct Perspectives on Neuroscience of Learning #61.txt 0.0
Distinct Perspectives on Neuroscience of Learning #67.txt 0.0
Distinct Perspectives on Neuroscience of Learning #70.txt 0.0
Distinct Perspectives on Neuroscience of Learning #75.txt 0.0
Distinct Perspectives on Neuroscience of Learning #84.txt 0.0
Distinct Perspectives on Neuroscience of Learning #9.txt 0.0
Distinct Perspectives on Renewable Energy Storage Technologies #26.txt 0.0
Distinct Perspectives on Renewable Energy Storage Technologies #27.txt 0.0
Distinct Perspectives on Renewable Energy Storage Technologies #30.txt 0.0
Distinct Perspectives on Renewable Energy Storage Technologies #44.txt 0.0
Distinct Perspectives on Renewable Energy Storage Technologies #64.txt 0.0
Distinct Perspectives on Renewable Energy Storage Technologies #73.txt 0.0
Distinct Perspectives on Renewable Energy Storage Technologies #74.txt 0.0
Distinct Perspectives on Renewable Energy Storage Technologies #77.txt 0.0
Distinct Perspectives on Renewable Energy Storage Technologies #86.txt 0.0
Distinct Perspectives on Renewable Energy Storage Technologies #99.txt 0.0
Distinct Perspectives on Sustainable Agriculture Practices #100.txt 0.0
Distinct Perspectives on Sustainable Agriculture Practices #15.txt 0.0
Distinct Perspectives on Sustainable Agriculture Practices #17.txt 0.0
Distinct Perspectives on Sustainable Agriculture Practices #19.txt 0.0
Distinct Perspectives on Sustainable Agriculture Practices #40.txt 0.0
Distinct Perspectives on Sustainable Agriculture Practices #45.txt 0.0
Distinct Perspectives on Sustainable Agriculture Practices #49.txt 0.0
Distinct Perspectives on Sustainable Agriculture Practices #55.txt 0.0
Distinct Perspectives on Sustainable Agriculture Practices #66.txt 0.0
Distinct Perspectives on Sustainable Agriculture Practices #76.txt 0.0
Distinct Perspectives on Telemedicine and Rural Healthcare #18.txt 0.0
Distinct Perspectives on Telemedicine and Rural Healthcare #2.txt 0.0
Distinct Perspectives on Telemedicine and Rural Healthcare #23.txt 0.0
Distinct Perspectives on Telemedicine and Rural Healthcare #31.txt 0.0
Distinct Perspectives on Telemedicine and Rural Healthcare #4.txt 0.0
Distinct Perspectives on Telemedicine and Rural Healthcare #6.txt 0.0
Distinct Perspectives on Telemedicine and Rural Healthcare #60.txt 0.0
Distinct Perspectives on Telemedicine and Rural Healthcare #68.txt 0.0
Distinct Perspectives on Telemedicine and Rural Healthcare #72.txt 0.0
Distinct Perspectives on Telemedicine and Rural Healthcare #79.txt 0.0
Distinct Perspectives on Telemedicine and Rural Healthcare #8.txt 0.0
Distinct Perspectives on Telemedicine and Rural Healthcare #81.txt 0.0
Distinct Perspectives on Telemedicine and Rural Healthcare #90.txt 0.0
Distinct Perspectives on Telemedicine and Rural Healthcare #98.txt 0.0
Distinct Perspectives on Urban Biodiversity and Green Spaces #10.txt 0.0
Distinct Perspectives on Urban Biodiversity and Green Spaces #29.txt 0.0
Distinct Perspectives on Urban Biodiversity and Green Spaces #36.txt 0.0
Distinct Perspectives on Urban Biodiversity and Green Spaces #37.txt 0.0
Distinct Perspectives on Urban Biodiversity and Green Spaces #41.txt 0.0
Distinct Perspectives on Urban Biodiversity and Green Spaces #58.txt 0.0"""


