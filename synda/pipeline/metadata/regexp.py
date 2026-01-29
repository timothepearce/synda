import re # importing the regexp lib to be able to find complex patterns in text

from sqlmodel import Session # synda records every step we take in a database
from synda.model.run import Run # represents the current "Job"
from synda.model.step import Step # represents the current "instruction"
from synda.pipeline.executor import Executor # this is the parent class, the "blueprint" we must follow to ensure our "machine" fits into the synda assembly
from synda.model.node import Node # a node is a single piece of data (like a sentence). Our job is to take a Node, find patterns and return a new Node with "sticky notes" attached : the patterns found
from synda.progress_manager import ProgressManager # controls the nice loading bar in the terminal, pure UX

class Regexp(Executor): # our worker is of type "Executor", it is inheriting from this parent class
    def __init__(self, session : Session, run : Run, step_model : Step): # our constructor
        super().__init__(session, run, step_model) # ensures that we do all the standard setup an Executor shall do
        self.progress = ProgressManager("METADATA") # initialize the loading bar 

    def execute(self, pending_nodes: list[Node], processed_nodes:list[Node]):
        results = [] # our "finished products"
        matches = self.config.parameters.matches # here self.config is the "Order Form" the user filled out, .parameters must be of the type RegexpParameters, .matches is the field in RegexParameters where the dictionary is stored
        with self.progress.task("Regex Matching...", len(pending_nodes)) as advance: #progress bar
            for node in pending_nodes: # we are looping across each pending node
                metadata = [] # this is a local list, we want a fresh list of "sticky notes" for every new sentence
                text = node.value # a Node object has an ID, a status and metadata. The .value is the actual string we want to search
                for label, pattern in matches.items(): # our internal loop, for every sentence we are going to iterate through the dictionary of patterns the user provided.
                    match = re.search(pattern, text) # look for the first occurence of the pattern in the text and return either a Match Object either none
                    if match : 
                        metadata_entry = {
                            "label" : label, # (e.g "PHONE")
                            "start" : match.start(), # (e.g 11)
                            "end" : match.end(), # (e.g 19)
                            "value" : match.group(), # (e.g 555-0199)
                        }
                        metadata.append(metadata_entry) # we are saving our "sticky note"
               # we create a new Node package with our "sticky notes"
                results.append(
                    Node(
                        parent_node_id = node.id,
                        value = node.value,
                        node_metadata = metadata
                    )
                )
                advance() # we "click" the advance button for the progress bar
        return results
        
