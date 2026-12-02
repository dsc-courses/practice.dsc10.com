# import yaml
# import os
# import glob
# import regex as re
# from bs4 import BeautifulSoup
# import lxml
# import shutil
# import stat
# import sys
# import warnings
# import time
# warnings.simplefilter('ignore')
# 

# DST_FOLDER = 'docs'

# GAUGE_COUNT = 0

# def get_stars_from_average(avg):
#     if avg > 89:
#         stars = 1
#     elif avg >= 75:
#         stars = 2
#     elif avg >= 50:
#         stars = 3
#     elif avg >= 30:
#         stars = 4
#     else:
#         stars = 5
#     return stars * '⭐️'


# def delete_folder(path):
#     '''Needed for Windows...
#        Taken from https://stackoverflow.com/questions/21261132/shutil-rmtree-to-remove-readonly-files
#     '''

#     def del_rw(action, name, exc):
#         os.chmod(name, stat.S_IWRITE)
#         os.remove(name)

#     return shutil.rmtree(path, onerror=del_rw)

# def format_assignment_name(name):
#     '''Takes in a string like 'fa21-final' and returns 'Fall 2021 Final Exam
#        Will need to update for discussions at some point <- lol these comments are out of date
#     '''
#     quarter, type = name.split('-')
#     season, year = quarter[:2], quarter[2:]
#     season = {'fa': 'Fall', 'wi': 'Winter', 'sp': 'Spring', 'su': 'Summer'}[season]
#     year = '20' + year

#     return season + ' ' + year + ' ' + type.title() + ' Exam'

# def format_md_path(name):
#     '''Example behavior is shown below.
#     >>> format_md_path('problems/sp22-midterm/q7-merge')
#     'problems/sp22-midterm/q7-merge.md'

#     # new use case for discussion (when there's problem-specific context)
#     >>> format_md_path('problems/sp22-midterm/q7-merge, problems/sp22-midterm/data-info-for-discussion')
#     'problems/sp22-midterm/q7-merge.md, problems/sp22-midterm/data-info-for-discussion.md'
    
#     '''
#     if ',' not in name:
#         return os.path.join('problems', f'{name}.md')
#     else:
#         names = name.split(', ')
#         if len(names) > 2:
#             raise Exception(f'Provided more than 2 files in a .yml file. For debugging: {name}')
#         return format_md_path(names[0]) + ', ' + format_md_path(names[1])

# def format_md_paths(names):
#     paths = [format_md_path(name) for name in names]
#     return paths

# def read_html_config(path):
#     f = open(path, 'r')
#     r = f.read()
#     f.close()
#     return r + '\n\n'

# def create_top_info(params, is_exam=True):

#     inst_info = f"**Instructor(s):** {params['instructors']}" if is_exam else ''

#     return f'''
# [&#8592; return to practice.dsc10.com](../index.html)

# ---

# {inst_info}

# {params['context']}

# ---

# '''
# # {'_Note: Solutions are currently hidden, and will be made visible at a later date._' if not params['show_solution'] else ''}


# def stitch(files, show_solution, toc=False):
#     '''Stitches individual .md files into a longer .md string with problems'''
#     paths = format_md_paths(files)
#     out = '\n\n'

#     if toc:
#         # Format a table of contents here
#         pass

#     for i, path in enumerate(paths):
#         # This case only happens for discussion worksheets, when we provide a question along with a "data info" sheet just for that question
#         if ', ' in path:
#             question_path, info_path = path.split(', ')
#             question_text = open(question_path, 'r').read()
#             info_text = open(info_path, 'r').read()

#             # Need to place the info text at the start of the question text
#             # So will replace the # BEGIN PROB in the question text with # BEGIN PROB {context}
#             r = question_text.replace("# BEGIN PROB", f"# BEGIN PROB {info_text} <br><br>")
#         else:
#             r = open(path, 'r', encoding='UTF-8').read()

#         q_out = process_problem(problem_str=r, problem_num=i+1, show_solution=show_solution)
#         q_out += '\n\n\n---\n\n\n'

#         out += q_out

#     return out

# # ---

# def pandoc(s, kind='md', flags=''):
#     '''Take in a string containing Markdown and return its HTML equivalent, via pandoc'''
#     assert kind == 'tex' or kind == 'md', 'kind must be tex or md'

#     if not os.path.exists('temp'):
#         os.mkdir('temp')

#     in_path = os.path.join('temp', f'temp.{kind}')
#     in_file = open(in_path, 'w', encoding='UTF-8')
#     in_file.write(s)
#     in_file.close()

#     src_path = os.path.join('temp', f'temp.{kind}')
#     dst_path = os.path.join('temp', 'temp.html')
#     os.system(f'pandoc -s --standalone --katex --from markdown-markdown_in_html_blocks+raw_html --metadata title=" " -s {src_path} {flags} -o {dst_path}')

#     out_path = os.path.join('temp', 'temp.html')
#     out_file = open(out_path, 'r', encoding='UTF-8') # CHANGED
#     out_s = out_file.read()
#     out_file.close()
#     delete_folder('temp')

#     soup = BeautifulSoup(out_s, features='lxml')
#     return str(soup.find('body')).replace('<body>', '').replace('</body>', '')

# def add_solution_box(solution_str, problem_num):
#     '''solution_str must be an HTML containing the solution text.'''

#     # Using . in attribute names does not work
#     if isinstance(problem_num, str) and '.' in problem_num:
#         problem_num = problem_num.replace('.', '_')

#     out = f'''
# <div class="accordion" id="accordionExample">
# <div class="accordion-item">
# <h2 class="accordion-header" id="heading{problem_num}">
# <button class="accordion-button" type="button" data-bs-toggle="collapse" data-bs-target="#collapse{problem_num}" aria-expanded="true" aria-controls="collapse{problem_num}">
# Click to view the solution.
# </button>
# </h2>
# <div id="collapse{problem_num}" class="accordion-collapse collapse collapse" aria-labelledby="heading{problem_num}" data-bs-parent="#accordionExample">
# <div class="accordion-body">
# {solution_str}
# </div>
# </div>
# </div>
# </div>


# '''
    
#     return out

# def process_MC_matches(matchobj):
#     '''Helper function for process_MC'''
#     global count

#     match_str = matchobj.group()
    
#     # Multiple choice (circular boxes)
#     if match_str.count('( )') >= 2:
#         exp = r'\( \) (.*)'
#         input_type = 'radio'
        
#     # Select all (square boxes)
#     elif match_str.count('[ ]') >= 2:
#         exp = r'\[ \] (.*)'
#         input_type = 'checkbox'
        
#     else:
#         print(match_str)
#         raise SyntaxError('How did this happen?')
        
#     choices = re.findall(exp, match_str)
#     out = '\n\n<ul class="task-list">\n'
#     for choice in choices:
#         processed_choice = pandoc(choice) # In case the choice includes Markdown
#         processed_choice = str(BeautifulSoup(processed_choice, features='lxml').find('p')).replace('<p>', '').replace('</p>', '')
#         out += f'<li><p><input type="{input_type}" disabled="" /> {processed_choice}</p></li>\n'
    
#     out += '</ul>\n\n'
    
#     return out

# def process_MC(problem_str):
#     '''Critical assumption: any problem with multiple choice or select all options has at least 2 choices'''

#     extract_exp = r'\n\n([[(] [])] [\d\D]+?)\n\n'
#     return re.sub(extract_exp, process_MC_matches, problem_str)


# def process_problem_no_subparts(problem_str, problem_num, show_solution, heading='##'):
#     '''Used for problems with no subparts, and to process individual subparts'''
    
#     if show_solution:
#         # Extract solution    
#         if '# BEGIN SOLUTION' in problem_str:
#             sep = 'SOLUTION'
#         elif '# BEGIN SOLN' in problem_str:
#             sep = 'SOLN'
#         else:
#             raise AssertionError('Neither # BEGIN SOLUTION nor # BEGIN SOLN were found')
            
#         pattern = r"([\d\D]*?)"
#         exp = f"# BEGIN {sep}{pattern}# END {sep}"

            
#         solution_str = re.findall(exp, problem_str)
        
#         if len(solution_str) != 1:
#             raise AssertionError('This should not happen')
        
#         # Pass solution_str through pandoc first, then give it the solution box
#         solution_str_html = pandoc(solution_str[0])
#         solution_processed = add_solution_box(solution_str_html, problem_num)

#         problem_only = re.sub(exp, '', problem_str)

#     else:

#         solution_processed = ''

#         # If the solution is there, we need to remove it first
#         contains_solution = False

#         if '# BEGIN SOLUTION' in problem_str:
#             sep = 'SOLUTION'
#             contains_solution = True
#         elif '# BEGIN SOLN' in problem_str:
#             sep = 'SOLN'
#             contains_solution = True
#         else:
#             # No solution was provided
#             pass

#         if contains_solution:
#             raw_pattern = r"([\d\D]*?)"
#             exp = f"# BEGIN {sep}{raw_pattern}# END {sep}"
#             problem_only = re.sub(exp, '', problem_str)
#         else:
#             problem_only = problem_str

#     # Get the problem text
#     problem_only = problem_only.replace('# BEGIN PROB', '').replace('# END PROB', '')

#     # Process MC/SA boxes in problem_only
#     problem_only = process_MC(problem_only)
    
#     # Put it all together
    
#     out = f'''
# {heading} Problem {problem_num}

# {problem_only}

# {solution_processed}

#     '''
    
#     return out

# SUBPART_REGEXP = r'# BEGIN SUBPROB([\d\D]*?)# END SUBPROB'
# # subpart_count = 0

# # def create_subpart_fn(problem_num, show_solution, heading):
# #     def subpart_fn(matchobj):
# #         global subpart_count
# #         subpart_count += 1
# #         match_str = re.findall(SUBPART_REGEXP, matchobj[0])[0]
# #         subprob_num = str(problem_num) + f'.{subpart_count}'
# #         return process_problem_no_subparts(match_str, subprob_num, show_solution, heading)
# #     return subpart_fn

# def process_problem_with_subparts(problem_str, problem_num, show_solution):
#     # Extract any content before the first # BEGIN SUBPROB
#     # preamble = problem_str[problem_str.index('# BEGIN PROB')+12:problem_str.index('# BEGIN SUBPROB')]
    
#     # out = f'## Problem {problem_num}\n\n{preamble}<br>\n\n'

#     problem_str = problem_str.replace('# BEGIN PROB', '').replace('# END PROB', '') \
#                              .replace('# BEGIN PROBLEM', '').replace('# END PROBLEM', '')

#     problem_str = f'## Problem {problem_num}\n{problem_str}'
#     # other idea
#     # while the number of matches is non-zero, replace the first match
#     # while len(re.findall(SUBPART_REGEXP, out)) > 0L
#     i = 0
#     while len(re.findall(SUBPART_REGEXP, problem_str)) > 0:
#         # Find the next unprocessed question
#         top_match = re.findall(SUBPART_REGEXP, problem_str)[0]

#         top_match_processed = process_problem_no_subparts(top_match, 
#                                                           str(problem_num) + f'.{i+1}',
#                                                           show_solution,
#                                                           heading='###')

#         top_match_processed = '<br>\n' + top_match_processed.replace(r'\ '[0], r'\\ '[:-1]) + '\n<br>'
#         problem_str = re.sub(SUBPART_REGEXP, top_match_processed, problem_str, count=1)
#         i += 1

#     # parts = re.findall(r, problem_str)

#     # here, instead of adding to the output, replace each occurrence of a match with its conversion

#     # out += re.sub(SUBPART_REGEXP, create_subpart_fn(problem_num, show_solution, heading='###'), problem_str)

#     # for i, part in enumerate(parts):
#         # out += process_problem_no_subparts(part, str(problem_num) + f'.{i+1}', show_solution, heading='###') + '\n\n<br>\n\n'
        
#     # Remove unnecessary spacing
#     problem_str = problem_str.replace('<br>\n\n<br>', '<br>')
#     return problem_str

# # renders stars
# AVG_REGEXP = r'<average>(\d+)<\/average>'
# def stars_repl(matchobj, exam=False):
#     # global GAUGE_COUNT
#     # GAUGE_COUNT += 1
#     avg_int = int(re.findall(AVG_REGEXP, matchobj[0])[0])
#     stars = get_stars_from_average(avg_int)
#     kind = 'exam' if exam else 'problem'
#     return f'<hr><h5>Difficulty: {stars}</h5><p>The average score on this {kind} was {avg_int}%.'

# # TOPICS_REGEXP = r'<topics>([A-Za-z ,]+)<\/topics>'
# # def topics_extraction(matchobj, exam=False):

# def process_problem(problem_str, problem_num, show_solution):

#     assert problem_str.count('# BEGIN PROB') == problem_str.count('# END PROB') == 1, 'Need exactly one # BEGIN PROB and # END PROB pair'
    
#     problem_str = re.sub(AVG_REGEXP, stars_repl, problem_str)

#     if '# BEGIN SUBPROB' in problem_str:
#         assert problem_str.count('# BEGIN SUBPROB') == problem_str.count('# END SUBPROB'), f'Different number of # BEGIN SUBPROB and # END SUBPROB in Problem {problem_num}'
#         return process_problem_with_subparts(problem_str, problem_num, show_solution)
    
#     else:
#         return process_problem_no_subparts(problem_str, problem_num, show_solution)

# # ---

# def process_page(path, is_exam=True):
#     '''Takes in a path to a YML file and returns a MD file with everything, along with the title of the page (which we access through params). Defaults to processing exams.'''
#     r_file = open(path, 'r')
#     r = r_file.read()
#     r_file.close()
#     params = yaml.safe_load(r)

#     if 'show_solution' not in params.keys():
#         params['show_solution'] = True
    
#     out = read_html_config('include-head.html')
#     out += create_top_info(params, is_exam=is_exam)

#     # Add information for the entire exam
#     if 'data_info' in params.keys():
#         info_path = os.path.join('problems', f'{params["data_info"]}.md')
#         info_file = open(info_path, 'r', encoding='UTF-8')
#         info = info_file.read()
#         info_file.close()

#         out += info + '\n\n --- \n\n'

#     out += stitch(params['problems'], params['show_solution'])

#     out += '$$ $$' # to enable latex always

#     if 'footer' in params.keys():
#         out += f'\n\n {params["footer"]} \n\n'

#     # Temporary summer add-on to collect feedback
#     out += '''
# ---

# #### 👋 Feedback: Find an error? Still confused? Have a suggestion? <a href="https://forms.gle/WZ71FchnXU1K154d7">Let us know here</u></a>.

# ---
    
# '''

#     if 'title' in params.keys():
#         title = params['title']
#     else:
#         title = None

#     # TODO: easily extract all files for a single final exam
#     # TODO: format PDFs for printing: https://stackoverflow.com/problems/1664049/can-i-force-a-page-break-in-html-printing
#     return out, title

# def write_page(path, called_from_write_all_pages=False):
#     '''Takes in a path to a YML file and writes the MD file, runs pandoc, deletes the MD file'''

#     sep = '/' if '/' in path else '\\'
#     assignment_name = path.split(sep)[-1].replace('.yml', '')

#     # is_discussion = 'disc' in path
#     is_exam = 'midterm' in path or 'final' in path

#     # Generate the Markdown
#     page, title = process_page(path, is_exam=is_exam)

#     # Write the Markdown
#     open_path = os.path.join(DST_FOLDER, f'{assignment_name}.md')
#     f = open(open_path, 'w', encoding='UTF-8') # CHANGED
#     f.write(page)
#     f.close()

#     # Convert to HTML
#     dst_folder_path = os.path.join(DST_FOLDER, assignment_name)

#     if not os.path.exists(dst_folder_path):
#         os.mkdir(dst_folder_path) # make folder

#     # If an assignment title wasn't defined in params, try and create it using the file name
#     # For discussions at least, we will specify it and process_page will return it
#     if not title:
#         title = format_assignment_name(assignment_name)
#     src_path = os.path.join(DST_FOLDER, f'{assignment_name}.md')
#     dst_path = os.path.join(DST_FOLDER, assignment_name, 'index.html')
#     css_path = os.path.join('..', 'assets', 'theme.css')
#     os.system(f'pandoc -s --standalone --katex --from markdown-markdown_in_html_blocks+raw_html -c {css_path} --metadata title="{title}" {src_path} -o {dst_path}')

#     # Delete the intermediate Markdown
#     os.remove(src_path)

#     # Copy over the images for just that page, but only if called individually
#     # If called in bulk, this shouldn't be run, since this is handled by
#     # write_all_pages
#     if not called_from_write_all_pages:
#         src_path = os.path.join('assets', 'images', assignment_name)
#         dst_path = os.path.join(DST_FOLDER, src_path)
#         if os.path.exists(src_path):
#             if os.path.exists(dst_path):
#                 shutil.rmtree(dst_path)
#             shutil.copytree(src_path, dst_path)

# def update_page(path):
#     '''Doesn't work for discussion files, yet.'''
#     sep = '/' if '/' in path else '\\'
#     assignment_name = path.split(sep)[-1].replace('.yml', '')

#     # Generate the Markdown
#     page = process_page(path)

#     # Write the Markdown
#     open_path = os.path.join(DST_FOLDER, f'{assignment_name}.md')
#     f = open(open_path, 'w')
#     f.write(page)
#     f.close()

#     dst_folder_path = os.path.join(DST_FOLDER, assignment_name)
#     # Make the function much faster by not requiring the folder to be recreated
#     if not os.path.exists(dst_folder_path):
#         os.mkdir(dst_folder_path) # make folder
    
#     title = format_assignment_name(assignment_name)
#     src_path = os.path.join(DST_FOLDER, f'{assignment_name}.md')
#     # Use a temp HTML file to write over than the main one inorder to minimize delay on viewing the page
#     tmp_path = os.path.join(DST_FOLDER, assignment_name, 'temp.html')
#     dst_path = os.path.join(DST_FOLDER, assignment_name, 'index.html')
#     css_path = os.path.join('..', 'assets', 'theme.css')
#     os.system(f'pandoc -s --standalone --katex --from markdown-markdown_in_html_blocks+raw_html -c {css_path} --metadata title="{title}" {src_path} -o {tmp_path}')

#     # Delete the intermediate Markdown
#     os.remove(src_path)
#     if os.path.exists(dst_path):
#         os.remove(dst_path)
#     os.rename(tmp_path, dst_path)


# def write_all_pages(dir='pages'):
#     '''Assumes all pages are specified in YML'''

#     if os.path.exists(DST_FOLDER):
#         delete_folder(DST_FOLDER)
#     os.mkdir(DST_FOLDER)

#     # Add CNAME back – this is a massive hack, but whatever
#     cname_path = os.path.join(DST_FOLDER, 'CNAME')
#     cname = open(cname_path, 'w')
#     cname.write('practice.dsc10.com')
#     cname.close()

#     page_paths = os.path.join(dir, '*', '*.yml')
#     all_paths = glob.glob(page_paths)
#     for path in all_paths:
#         write_page(path, called_from_write_all_pages=True)

#     # Copy over images/scripts
#     # os.mkdir(f'{DST_FOLDER}/assets/')
#     # os.system(f'cp -R assets/ {DST_FOLDER}/assets/')
#     dst_path = os.path.join(DST_FOLDER, 'assets')
#     shutil.copytree('assets', dst_path)

# def create_index():
#     f_index = open('index.md', 'r')
#     index_src = f_index.read()
#     f_index.close()

#     out = read_html_config('include-head.html')
#     out += '\n' + index_src

#     src_path = os.path.join(DST_FOLDER, 'index.md')
#     f = open(src_path, 'w')
#     f.write(out)
#     f.close()

#     css_path = os.path.join('assets', 'theme.css')
#     src_path = os.path.join(DST_FOLDER, 'index.md')
#     dst_path = os.path.join(DST_FOLDER, 'index.html')
#     os.system(f'pandoc -c {css_path} -s {src_path} -o {dst_path}')
#     os.remove(src_path)

#     # Remove pre-defined title
#     src_path = os.path.join(DST_FOLDER, 'index.html')
#     f = open(src_path, 'r')
#     r = f.read()
#     f.close()

#     r = re.sub(r'<h1 class="title">.*?</h1>', '', r)
#     f = open(src_path, 'w')
#     f.write(r)
#     f.close()

# if __name__ == '__main__':
#     # No arguments: run all
#     if len(sys.argv) == 1:
#         write_all_pages()
#         create_index()

#     elif sys.argv[1] == 'index':
#         create_index()

#     elif sys.argv[1] == "listen":
#             # Obtain the file paths for all markdown files.
#             # We will be looking to see if the modification time changes to signal an update
#             page_paths = os.path.join('pages', '*', '*.yml')
#             all_paths = glob.glob(page_paths)
            
#             # This creates an array that contains an entry for each yml file containing all the yml and md paths related to it.
#             # These are all the files we would want to check for edits.
#             listen_files = []
#             for path in all_paths:
#                 r_file = open(path, 'r')
#                 r = r_file.read()
#                 r_file.close()
#                 params = yaml.safe_load(r)
#                 listen_files += [[path] + list(map(lambda x: os.path.join("problems",x + ".md"),params.get("problems",[])))]

#             # This uses the same format as the listen_files variable to store the timestamp info for each file.
#             # Timestamps are used to check for file changes to signal updates.
#             cached_stamp = []
#             for i,section in enumerate(listen_files):
#                 cached_stamp += [[]]
#                 for file in section:
#                     cached_stamp[i] += [os.stat(file).st_mtime]


#             # Beginning of listening loop.
#             # This is based on the second response to this post: https://stackoverflow.com/questions/182197/how-do-i-watch-a-file-for-changes            
#             while True:
#                 try:
#                     # Every second
#                     time.sleep(1)
#                     # For each markdown file
#                     for i, section in enumerate(listen_files):
#                         for j, path in enumerate(section):
#                             # Get the last modified time stamp
#                             stamp = os.stat(path).st_mtime
#                             # Compare to currently cached timestamp
#                             # If its different then the file in questions has been modified and needs to be reflected on the html file
#                             if stamp != cached_stamp[i][j]:
#                                 # When a yml file is updated, we also need to update the files listened to reflect changes
#                                 # to the problem section
#                                 if ".yml" in path:
#                                     print(f"Updating tracked problems for {section[0]}")
#                                     r_file = open(path, 'r')
#                                     r = r_file.read()
#                                     r_file.close()
#                                     new_problems = yaml.safe_load(r).get("problems",[])
#                                     # Replace old listened files with new listened files to reflects changes to the .yml file
#                                     listen_files[i] = [path] + list(map(lambda x: os.path.join("problems",x + ".md"),new_problems))
#                                     cached_stamp[i] = [os.stat(file).st_mtime for file in listen_files[i]]
#                                 # Update cached timestamp to reflect the update
#                                 cached_stamp[i][j] = stamp
#                                 print(f"Updating: {section[0]}")
#                                 # Update the new HTML folder
#                                 update_page(section[0])
#                                 print("Finished Updating! Refresh the .html file on your browser to see changes!")
#                                 break
#                 except KeyboardInterrupt:
#                     break
#     else:
#         for page in sys.argv[1:]:
#             write_page(page)


import os
import glob
import shlex
import shutil
import stat
import sys
import warnings
import time

try:
    import yaml
    import regex as re
    from bs4 import BeautifulSoup
    import lxml
    import pypandoc
except ModuleNotFoundError as err:
    sys.exit(f"Missing package '{err.name}'. Run the site with uv, for example: uv run run.py")

from utils.pandoc_tool import PandocError, check_pandoc_version, run_pandoc

from collections import defaultdict
warnings.simplefilter('ignore')

DST_FOLDER = 'docs'

# Bare `--katex` uses local paths on Ubuntu CI; CDN keeps GitHub Pages math working.
PANDOC_KATEX = '--katex=https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/'

# Every pandoc call that renders page content starts with these.
PANDOC_PAGE_ARGS = [
    '-s', '--standalone', PANDOC_KATEX,
    '--from', 'markdown-markdown_in_html_blocks+raw_html',
]

GAUGE_COUNT = 0


class ProblemError(Exception):
    """A problem file couldn't be processed. The message names the file."""


def problem_src(md_path):
    '''The problem's source file, as an ID that's the same on every page it appears on.
    >>> problem_src('problems/fa25-final/q03-snow.md')
    'fa25-final/q03-snow'

    The progress tracker saves progress under this ID, so a problem marked done on
    a lecture or discussion page also counts for its exam, and the other way around.
    A discussion entry "question.md, info.md" is identified by its question file.'''
    question_path = md_path.split(', ')[0]
    rel = os.path.relpath(question_path, 'problems')
    return os.path.splitext(rel)[0].replace(os.sep, '/')

def process_problem_file(path, **kwargs):
    """Run process_problem, and make any failure name the problem file at fault."""
    try:
        return process_problem(src=problem_src(path), **kwargs)
    except (AssertionError, PandocError) as err:
        raise ProblemError(f"{path}: {err}") from err

def get_stars_from_average(avg):
    if avg >= 90:
        stars = 1
    elif avg >= 75:
        stars = 2
    elif avg >= 50:
        stars = 3
    elif avg >= 30:
        stars = 4
    else:
        stars = 5
    return stars * '⭐️'


def delete_folder(path):
    '''Needed for Windows...
       Taken from https://stackoverflow.com/questions/21261132/shutil-rmtree-to-remove-readonly-files
    '''

    def del_rw(action, name, exc):
        os.chmod(name, stat.S_IWRITE)
        os.remove(name)

    return shutil.rmtree(path, onerror=del_rw)

def format_assignment_name(name):
    '''Takes in a string like 'fa21-final' and returns 'Fall 2021 Final Exam
       Will need to update for discussions at some point <- lol these comments are out of date
    '''
    quarter, type = name.split('-')
    season, year = quarter[:2], quarter[2:]
    season = {'fa': 'Fall', 'wi': 'Winter', 'sp': 'Spring', 'su': 'Summer'}[season]
    year = '20' + year

    return season + ' ' + year + ' ' + type.title() + ' Exam'

def format_md_path(name):
    '''Example behavior is shown below.
    >>> format_md_path('problems/sp22-midterm/q7-merge')
    'problems/sp22-midterm/q7-merge.md'

    # new use case for discussion (when there's problem-specific context)
    >>> format_md_path('problems/sp22-midterm/q7-merge, problems/sp22-midterm/data-info-for-discussion')
    'problems/sp22-midterm/q7-merge.md, problems/sp22-midterm/data-info-for-discussion.md'
    
    '''
    # Makes sure name path has correct slashes (\ for windows, / for mac, etc)
    name = os.path.normpath(name)
    if ',' not in name:
        return os.path.join('problems', f'{name}.md')
    else:
        names = name.split(', ')
        if len(names) > 2:
            raise Exception(f'Provided more than 2 files in a .yml file. For debugging: {name}')
        return format_md_path(names[0]) + ', ' + format_md_path(names[1])

def format_md_paths(names):
    paths = [format_md_path(name) for name in names]
    return paths

def read_html_config(path):
    f = open(path, 'r', encoding="UTF-8")
    r = f.read()
    f.close()
    return r + '\n\n'

def tab_title(title):
    '''Pandoc args for the browser tab's title. pagetitle sets only <title>, not the heading on the page.'''
    return ['--metadata', f'pagetitle=💪 {title}']

def read_nav(root=''):
    '''Returns the top menu bar from include-nav.html.
       root is the path from the page to docs/: '' for the homepage, '../' for pages one folder down.'''
    home = f'{root}index.html' if root else ''
    return read_html_config('include-nav.html').replace('{root}', root).replace('{home}', home)

def create_top_info(params, is_exam=True):

    inst_info = f"**Instructor(s):** {params['instructors']}" if is_exam else ''

    return f'''
[&#8592; return to practice.dsc10.com](../index.html)

---

{inst_info}

{params['context']}

---

'''
# {'_Note: Solutions are currently hidden, and will be made visible at a later date._' if not params['show_solution'] else ''}


def stitch(files, show_solution, toc=False):
    '''Stitches individual .md files into a longer .md string with problems'''
    paths = format_md_paths(files)
    out = '\n\n'

    if toc:
        # Format a table of contents here
        pass

    for i, path in enumerate(paths):
        # This case only happens for discussion worksheets, when we provide a question along with a "data info" sheet just for that question
        if ', ' in path:
            question_path, info_path = path.split(', ')
            question_text = open(question_path, 'r').read()
            info_text = open(info_path, 'r').read()

            # Need to place the info text at the start of the question text
            # So will replace the # BEGIN PROB in the question text with # BEGIN PROB {context}
            r = question_text.replace("# BEGIN PROB", f"# BEGIN PROB {info_text} <br><br>")
        else:
            r = open(path, 'r', encoding='UTF-8').read()

        # parse front matter once and extract a visible lecture pill
        front, body = parse_frontmatter(r)

        lec = front.get("lecture")
        lec_txt = None
        if isinstance(lec, list) and lec:
            lec_txt = ", ".join(str(int(x)) for x in sorted({int(x) for x in lec}))
        elif isinstance(lec, int):
            lec_txt = str(lec)
        elif isinstance(lec, str) and lec.strip():
            parts = re.split(r"[,\s]+", lec.strip())
            nums = [int(p) for p in parts if p]
            if nums:
                lec_txt = ", ".join(str(x) for x in sorted(set(nums)))

        # A <p>, not a <div>: pandoc parses a line starting with <div> as its own
        # section and misses the </div> at the end of the line, which left the
        # section unclosed and the HTML malformed (a "Div ... unclosed" warning).
        lecture_html = (
            f"<p class='meta'><span class='pill pill-lecture' title='Lecture number(s)'>Lecture {lec_txt}</span></p>\n"
            if lec_txt else ""
        )

        # Pass body (content without front matter) so it renders cleanly
        q_out = process_problem_file(path, problem_str=body, problem_num=i+1, show_solution=show_solution, lecture_html=lecture_html)
        q_out += '\n\n\n---\n\n\n'

        out += q_out

    return out

# ---

def pandoc(s, kind='md', flags=''):
    '''Take in a string containing Markdown and return its HTML equivalent, via pandoc'''
    assert kind == 'tex' or kind == 'md', 'kind must be tex or md'

    if not os.path.exists('temp'):
        os.mkdir('temp')

    in_path = os.path.join('temp', f'temp.{kind}')
    in_file = open(in_path, 'w', encoding='UTF-8')
    in_file.write(s)
    in_file.close()

    src_path = os.path.join('temp', f'temp.{kind}')
    dst_path = os.path.join('temp', 'temp.html')
    run_pandoc([*PANDOC_PAGE_ARGS, '--metadata', 'title= ', '-s', src_path, *shlex.split(flags), '-o', dst_path], source='a Markdown snippet')

    out_path = os.path.join('temp', 'temp.html')
    out_file = open(out_path, 'r', encoding='UTF-8') # CHANGED
    out_s = out_file.read()
    out_file.close()
    delete_folder('temp')

    soup = BeautifulSoup(out_s, features='lxml')
    return str(soup.find('body')).replace('<body>', '').replace('</body>', '')

def add_solution_box(solution_str, problem_num):
    '''solution_str must be an HTML containing the solution text.'''

    # Using . in attribute names does not work
    if isinstance(problem_num, str) and '.' in problem_num:
        problem_num = problem_num.replace('.', '_')

    out = f'''
<div class="accordion" id="accordionExample">
<div class="accordion-item">
<h2 class="accordion-header" id="heading{problem_num}">
<button class="accordion-button" type="button" data-bs-toggle="collapse" data-bs-target="#collapse{problem_num}" aria-expanded="true" aria-controls="collapse{problem_num}">
Click to view the solution.
</button>
</h2>
<div id="collapse{problem_num}" class="accordion-collapse collapse collapse" aria-labelledby="heading{problem_num}" data-bs-parent="#accordionExample">
<div class="accordion-body">
{solution_str}
</div>
</div>
</div>
</div>


'''
    
    return out

def process_MC_matches(matchobj):
    '''Helper function for process_MC'''
    global count

    match_str = matchobj.group()
    
    # Multiple choice (circular boxes)
    if match_str.count('( )') >= 2:
        exp = r'\( \) (.*)'
        input_type = 'radio'
        
    # Select all (square boxes)
    elif match_str.count('[ ]') >= 2:
        exp = r'\[ \] (.*)'
        input_type = 'checkbox'
        
    else:
        print(match_str)
        raise SyntaxError('How did this happen?')
        
    choices = re.findall(exp, match_str)
    out = '\n\n<ul class="task-list">\n'
    for choice in choices:
        processed_choice = pandoc(choice) # In case the choice includes Markdown
        processed_choice = str(BeautifulSoup(processed_choice, features='lxml').find('p')).replace('<p>', '').replace('</p>', '')
        out += f'<li><p><input type="{input_type}" disabled="" /> {processed_choice}</p></li>\n'
    
    out += '</ul>\n\n'
    
    return out

def process_MC(problem_str):
    '''Critical assumption: any problem with multiple choice or select all options has at least 2 choices'''

    extract_exp = r'\n\n([[(] [])] [\d\D]+?)\n\n'
    return re.sub(extract_exp, process_MC_matches, problem_str)


def process_problem_no_subparts(problem_str, problem_num, show_solution, heading='##', lecture_html="", attrs=""):
    '''Used for problems with no subparts, and to process individual subparts'''
    
    if show_solution:
        # Extract solution    
        if '# BEGIN SOLUTION' in problem_str:
            sep = 'SOLUTION'
        elif '# BEGIN SOLN' in problem_str:
            sep = 'SOLN'
        else:
            raise AssertionError('Neither # BEGIN SOLUTION nor # BEGIN SOLN were found')
            
        pattern = r"([\d\D]*?)"
        exp = f"# BEGIN {sep}{pattern}# END {sep}"

            
        solution_str = re.findall(exp, problem_str)
        
        if len(solution_str) != 1:
            raise AssertionError('This should not happen')
        
        # Pass solution_str through pandoc first, then give it the solution box
        solution_str_html = pandoc(solution_str[0])
        solution_processed = add_solution_box(solution_str_html, problem_num)

        problem_only = re.sub(exp, '', problem_str)

    else:

        solution_processed = ''

        # If the solution is there, we need to remove it first
        contains_solution = False

        if '# BEGIN SOLUTION' in problem_str:
            sep = 'SOLUTION'
            contains_solution = True
        elif '# BEGIN SOLN' in problem_str:
            sep = 'SOLN'
            contains_solution = True
        else:
            # No solution was provided
            pass

        if contains_solution:
            raw_pattern = r"([\d\D]*?)"
            exp = f"# BEGIN {sep}{raw_pattern}# END {sep}"
            problem_only = re.sub(exp, '', problem_str)
        else:
            problem_only = problem_str

    # Get the problem text
    problem_only = problem_only.replace('# BEGIN PROB', '').replace('# END PROB', '')

    # Process MC/SA boxes in problem_only
    problem_only = process_MC(problem_only)
    
    # Put it all together
    
    out = f'''
{heading} Problem {problem_num}{attrs}
{lecture_html}

{problem_only}

{solution_processed}

    '''
    
    return out

SUBPART_REGEXP = r'# BEGIN SUBPROB([\d\D]*?)# END SUBPROB'

def process_problem_with_subparts(problem_str, problem_num, show_solution, lecture_html="", attrs=""):
    problem_str = problem_str.replace('# BEGIN PROB', '').replace('# END PROB', '') \
                             .replace('# BEGIN PROBLEM', '').replace('# END PROBLEM', '')

    # Add the lecture pill once at the top of the problem
    problem_str = f'## Problem {problem_num}{attrs}\n{lecture_html}{problem_str}'
    i = 0
    while len(re.findall(SUBPART_REGEXP, problem_str)) > 0:
        top_match = re.findall(SUBPART_REGEXP, problem_str)[0]

        top_match_processed = process_problem_no_subparts(top_match, 
                                                          str(problem_num) + f'.{i+1}',
                                                          show_solution,
                                                          heading='###',
                                                          lecture_html="")  # no pill per subpart

        top_match_processed = '<br>\n' + top_match_processed.replace(r'\ '[0], r'\\ '[:-1]) + '\n<br>'
        problem_str = re.sub(SUBPART_REGEXP, top_match_processed, problem_str, count=1)
        i += 1

    problem_str = problem_str.replace('<br>\n\n<br>', '<br>')
    return problem_str

# ===== Lecture-page helpers (Step 2) =====

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*(.*)\Z", re.DOTALL)

def _parse_frontmatter(text: str):
    """Return (frontmatter_dict, body_without_frontmatter)."""
    m = FRONTMATTER_RE.match(text)
    if not m:
        return {}, text
    fm_raw, body = m.group(1), m.group(2)
    try:
        data = yaml.safe_load(fm_raw) or {}
        if not isinstance(data, dict):
            data = {}
    except Exception:
        data = {}
    return data, body

def _normalize_lecture_tag(value):
    """Normalize 'lecture' tag into a list of ints."""
    if value is None:
        return []
    if isinstance(value, int):
        return [value]
    if isinstance(value, list):
        out = []
        for v in value:
            try:
                out.append(int(v))
            except Exception:
                pass
        return sorted(set(out))
    # strings like "14, 18" or "[14, 18]"
    s = str(value).strip()
    if not s:
        return []
    if s.startswith('[') and s.endswith(']'):
        try:
            arr = yaml.safe_load(s)
            return _normalize_lecture_tag(arr)
        except Exception:
            pass
    parts = re.split(r"[,\s]+", s)
    out = []
    for p in parts:
        if p:
            try:
                out.append(int(p))
            except Exception:
                pass
    return sorted(set(out))

def _term_sort_key(page_name):
    """'fa24-quiz1' -> 20244, so later terms sort higher. Non-term pages (disc01) -> 0."""
    m = re.match(r"(wi|sp|su|fa)(\d\d)-", page_name)
    if not m:
        return 0
    season = {'wi': 1, 'sp': 2, 'su': 3, 'fa': 4}[m.group(1)]
    return int('20' + m.group(2)) * 10 + season

def _average_of_problem(body):
    """Mean of all <average> scores in a problem, or None if it has none."""
    avgs = [int(a) for a in re.findall(AVG_REGEXP, body)]
    return sum(avgs) / len(avgs) if avgs else None

def _problem_path_from_page_entry(entry):
    """Return the question/problem path for a pages/*.yml problem entry."""
    question_name = entry.split(', ')[0]
    return os.path.join('problems', f'{question_name}.md')

def _lecture_source_paths():
    """
    Return canonical problem sources for lecture pages.

    Discussion pages mostly reuse exam/quiz problems, so include only exams,
    quizzes, and Discussion 1's own page to avoid duplicated practice problems.
    Pages with show_solution: false are skipped, so their solutions stay hidden.

    Returns a sorted list of (problem_path, page_name, page_title, position, data_info),
    where position is the problem's number on that page. A problem used on
    several pages is attributed to its exam or quiz before Discussion 1.
    """
    page_paths = []
    page_paths.extend(sorted(glob.glob(os.path.join('pages', 'exams', '*.yml'))))
    page_paths.extend(sorted(glob.glob(os.path.join('pages', 'quizzes', '*.yml'))))
    page_paths.append(os.path.join('pages', 'disc', 'disc01.yml'))

    out = {}
    for page_path in page_paths:
        if not os.path.exists(page_path):
            continue
        with open(page_path, 'r', encoding='UTF-8') as f:
            params = yaml.safe_load(f) or {}
        # Lecture pages always show solutions, so a hidden page can't be a source.
        if not params.get('show_solution', True):
            continue
        page_name = os.path.basename(page_path).replace('.yml', '')
        page_title = params.get('title') or format_assignment_name(page_name)
        data_info = params.get('data_info') if os.path.basename(os.path.dirname(page_path)) in ('exams', 'quizzes') else None
        for position, entry in enumerate(params.get('problems', []), start=1):
            problem_path = _problem_path_from_page_entry(entry)
            if os.path.exists(problem_path) and problem_path not in out:
                out[problem_path] = (problem_path, page_name, page_title, position, data_info)

    return sorted(out.values())

def _dedupe_key_for_lecture(body):
    """Normalize a problem body enough to identify repeated copies."""
    body = re.sub(AVG_REGEXP, '', body)
    body = re.sub(r'\s+', ' ', body)
    return body.strip()

def collect_problems_by_lecture():
    """
    Scan canonical exam, quiz, and Discussion 1 problems; group by lecture number.
    Returns: dict[int, list[dict]] with keys like 1..25 and items:
      {'path', 'page', 'title', 'q', 'body', 'avg', 'term', 'data_info'}
    Each list is sorted easiest first (highest average score), with problems
    that have no average last; ties go to the newest term.
    """
    out = defaultdict(list)
    seen_by_lecture = defaultdict(set)
    for md, page, title, q, data_info in _lecture_source_paths():
        with open(md, 'r', encoding='UTF-8') as f:
            raw = f.read()
        fm, body = _parse_frontmatter(raw)
        lecs = _normalize_lecture_tag(fm.get('lecture'))
        if not lecs:
            continue
        dedupe_key = _dedupe_key_for_lecture(body)
        for L in lecs:
            if dedupe_key in seen_by_lecture[L]:
                continue
            seen_by_lecture[L].add(dedupe_key)
            out[L].append({'path': md, 'page': page, 'title': title, 'q': q, 'body': body,
                           'avg': _average_of_problem(body), 'term': _term_sort_key(page),
                           'data_info': data_info})
    for L in out:
        out[L].sort(key=lambda d: (d['avg'] is None, -(d['avg'] or 0), -d['term']))
    return out

# --- Fix asset paths for lecture pages (depth: docs/lectures/lecN/) ---
_ASSET_ROOTS = ("assets/", "pdfs/", "static/")

def _normalize_from_lecture(url: str) -> str:
    """Make asset/link URLs correct from docs/lectures/lecN/index.html."""
    # ignore absolute, anchors, data URIs
    if "://" in url or url.startswith(("data:", "#")):
        return url

    # already correct for lecN page depth
    if url.startswith("../../"):
        return url
    # Problems are written to sit one folder below docs/, so ../ means docs/:
    # ../assets/..., ../pdfs/..., and links to other pages like ../fa21-midterm/index.html
    if url.startswith("../"):
        return f"../{url}"                    # -> ../../...

    for root in _ASSET_ROOTS:
        if url.startswith(f"./{root}"):
            return f"../../{url[2:]}"         # ./assets/... -> ../../assets/...
        if url.startswith(root):
            return f"../../{url}"             # assets/... -> ../../assets/...
    return url

def strip_lecture_video_intro(markdown: str) -> str:
    """Omit the standard exam video preamble only in lecture descriptions.

    Require both the leading Video heading and its separator so an unfamiliar
    format is preserved instead of risking removal of dataset content.
    """
    intro = re.match(
        r'\A\s*#{1,6}[ \t]+Video(?:[ \t]+🎥)?[ \t]*\r?\n'
        r'.*?^---[ \t]*(?:\r?\n|\Z)',
        markdown, flags=re.MULTILINE | re.DOTALL,
    )
    return markdown[intro.end():].lstrip() if intro else markdown


def rewrite_paths_for_lecture(md_or_html: str) -> str:
    """
    Rewrites:
      - Markdown:  ![](assets/...) / [pdf](pdfs/...) etc.
      - HTML:      <img src="...">, <a href="...">, <source src>, <link href>
    so they resolve from docs/lectures/lecN/index.html.
    """
    s = md_or_html

    # Markdown images/links
    md_img  = re.compile(r'(!\[[^\]]*\]\()([^)\s]+)')
    md_link = re.compile(r'(\[[^\]]*\]\()([^)\s]+)')
    # The patterns stop before the closing ")", so it stays in place; don't add another
    s = md_img.sub (lambda m: m.group(1) + _normalize_from_lecture(m.group(2)), s)
    s = md_link.sub(lambda m: m.group(1) + _normalize_from_lecture(m.group(2)), s)

    # HTML attributes
    html_attr = re.compile(r'(\b(?:src|href)=["\'])([^"\']+)(["\'])', re.I)
    s = html_attr.sub(lambda m: m.group(1) + _normalize_from_lecture(m.group(2)) + m.group(3), s)

    return s



# Shown at the top of each lecture page. Lectures not listed don't get a topics line.
LECTURE_TOPICS = {
    1: "Introduction.",
    2: "Expressions and data types.",
    3: "Strings and arrays.",
    4: "Arrays and DataFrames.",
    5: "Querying and grouping.",
    6: "Grouping and data visualization.",
    7: "Distributions and histograms.",
    8: "Functions and applying.",
    9: "Grouping on multiple columns, merging.",
    10: "Conditional statements and iteration.",
    11: "Probability.",
    12: "Simulation.",
    13: "Distributions and sampling.",
    14: "Bootstrapping and confidence intervals.",
    15: "Confidence intervals, center, and spread.",
    16: "Standardization and the normal distribution.",
    17: "The Central Limit Theorem.",
    18: "Choosing sample sizes, statistical models.",
    19: "Hypothesis testing.",
    20: "Hypothesis testing and total variation distance.",
    21: "TVD, hypothesis testing, and permutation testing.",
    22: "Permutation testing.",
    23: "Correlation.",
    24: "Regression and least squares.",
    25: "Residuals and inference.",
}

LECTURE_SORT_BUTTONS = '''<style>
.lec-sort { display: flex; justify-content: flex-start; margin: 4px 0 12px; }
.lec-sort-box { display: inline-flex; align-items: center; gap: 8px; background: #e7f1ff; border: 1px solid rgba(0, 0, 0, 0.125); border-radius: 6px; padding: 6px 6px 6px 12px; }
.lec-sort-box p { margin: 0; }
.lec-sort-box label { font-size: 0.9em; font-weight: 600; color: #0c63e4; margin-right: 6px; }
</style>
<div class="lec-sort"><div class="lec-sort-box">
<label for="lec-sort-select">Sort by</label>
<select id="lec-sort-select" class="form-select form-select-sm" autocomplete="off" style="display: inline-block; width: auto;">
<option value="easiest" selected>Easiest to hardest</option>
<option value="hardest">Hardest to easiest</option>
<option value="newest">Newest to oldest</option>
<option value="oldest">Oldest to newest</option>
</select>
</div></div>
'''

# Reorders the .lec-problem divs and renumbers their "Problem N" / "Problem N.k" headings.
# Problems without a score (difficulty orders) or a term (date orders) always stay last.
LECTURE_SORT_SCRIPT = '''
<script>
(function () {
  var select = document.getElementById('lec-sort-select');
  if (!select) return;
  var avg = function (el) { return el.dataset.avg === undefined ? null : parseFloat(el.dataset.avg); };
  var term = function (el) { var t = parseInt(el.dataset.term, 10); return t ? t : null; };
  var by = function (key, dir) {
    return function (a, b) {
      var x = key(a), y = key(b);
      if (x === null || y === null) return (x === null) - (y === null);
      return dir * (x - y);
    };
  };
  // Note: avoid writing "](" in this script; rewrite_paths_for_lecture would treat it as a Markdown link.
  var then = function (first, second) {
    return function (a, b) { return first(a, b) || second(a, b); };
  };
  var orders = {
    easiest: then(by(avg, -1), by(term, -1)),
    hardest: then(by(avg, 1), by(term, -1)),
    newest: then(by(term, -1), by(avg, -1)),
    oldest: then(by(term, 1), by(avg, -1))
  };
  select.addEventListener('change', function () {
    var problems = Array.from(document.querySelectorAll('.lec-problem'));
    if (!problems.length) return;
    var parent = problems[0].parentNode;
    problems.sort(orders[select.value]).forEach(function (el, i) {
      parent.appendChild(el);
      el.querySelectorAll('h2, h3').forEach(function (h) {
        // Change only the heading's text, not the whole heading, so the
        // progress tracker's buttons inside it are kept. Pandoc can wrap a
        // long heading line between "Problem" and the number, hence \\s+.
        var t = h.firstChild;
        if (t && t.nodeType === 3 && /^Problem\\s+\\d+/.test(t.nodeValue)) {
          t.nodeValue = t.nodeValue.replace(/^Problem\\s+\\d+/, 'Problem ' + (i + 1));
        }
      });
    });
  });
})();
</script>
'''

def write_lecture_pages():
    """
    Create docs/lectures/lec{N}/index.html for each lecture N.
    - Matches the exam pages layout (no extra wrapper).
    - Root link works from nested path.
    - Assets/images/pdf links rewritten to ../../...
    - Strip Pandoc's H1 .title for visual consistency.
    """
    problems_by_lec = collect_problems_by_lecture()
    if not problems_by_lec:
        return []

    base = os.path.join(DST_FOLDER, 'lectures')
    os.makedirs(base, exist_ok=True)

    written = []
    data_descriptions = {}
    for L in sorted(problems_by_lec.keys()):
        items = problems_by_lec[L]

        # Use the same include-head the exams use,
        # but fix the CSS path depth for /docs/lectures/lecN/
        head_html = read_html_config('include-head.html').replace(
            'href="assets/theme.css"', 'href="../../assets/theme.css"'
        )

        page_md  = head_html
        page_md += read_nav('../../')
        page_md += """
[&#8592; return to practice.dsc10.com](../../index.html)

---

"""
        page_md += f"# Lecture {L} — Collected Practice Questions\n\n"
        if L in LECTURE_TOPICS:
            page_md += f"**Topics:** {LECTURE_TOPICS[L]}\n\n"
        page_md += (
            f"Below are practice problems tagged for Lecture **{L}** "
            f"(rendered directly from the original exam/quiz sources). "
            f"By default, problems are sorted from easiest to hardest by average score; "
            f"problems without a score are listed last.\n\n"
        )
        page_md += LECTURE_SORT_BUTTONS + "\n---\n\n"

        # Append problems (rewrite asset paths so images/pdfs work from /lectures/lecN/)
        # Each problem is wrapped in a fenced div so the sort buttons can reorder it.
        for i, item in enumerate(items, start=1):
            body_fixed = rewrite_paths_for_lecture(item['body'])
            q_html = process_problem_file(item['path'], problem_str=body_fixed, problem_num=i, show_solution=True)

            src_line = (
                f'<p class="meta"><em>Source:</em> '
                f'<a href="../../{item["page"]}/index.html#problem-{item["q"]}">'
                f'Question {item["q"]} from {item["title"]}</a></p>\n'
            )

            description = ''
            if item.get('data_info'):
                info_path = os.path.join('problems', f'{item["data_info"]}.md')
                if info_path not in data_descriptions:
                    with open(info_path, encoding='utf-8') as info_file:
                        data_descriptions[info_path] = rewrite_paths_for_lecture(strip_lecture_video_intro(info_file.read()))
                # Raw HTML fences keep the wrapper intact while Pandoc renders the
                # shared Markdown, tables, math, and unique heading/code IDs normally.
                description = (
                    '\n```{=html}\n<details class="lec-data-description">\n'
                    '<summary>View data description</summary>\n'
                    '<div class="lec-data-description-body">\n```\n\n'
                    + data_descriptions[info_path]
                    + '\n\n```{=html}\n</div>\n</details>\n```\n\n'
                )

            avg_attr = f' data-avg="{item["avg"]:.2f}"' if item['avg'] is not None else ''
            page_md += (
                f'::: {{.lec-problem{avg_attr} data-term="{item["term"]}"}}\n'
                + src_line + description + q_html + "\n\n---\n\n:::\n\n"
            )

        page_md += LECTURE_SORT_SCRIPT

        # Write temp MD -> HTML (mirror exams: keep pandoc simple and strip auto title)
        lec_dir = os.path.join(base, f'lec{L}')
        os.makedirs(lec_dir, exist_ok=True)
        md_tmp = os.path.join(DST_FOLDER, f'lec{L}.md')
        with open(md_tmp, 'w', encoding='UTF-8') as f:
            f.write(page_md)

        dst_html = os.path.join(lec_dir, 'index.html')
        css_path = '../../assets/theme.css'  # a URL, so always forward slashes (os.path.join gives \ on Windows)
        run_pandoc(
            [*PANDOC_PAGE_ARGS, '-c', css_path, '--metadata', f'title=Lecture {L} — Practice', *tab_title(f'Lecture {L} — Practice'), md_tmp, '-o', dst_html],
            source=f'the Lecture {L} page',
        )
        os.remove(md_tmp)

        with open(dst_html, 'r', encoding='utf-8') as f:
            html = f.read()

        # strip Pandoc title (existing line)
        html = re.sub(r'<h1 class="title">.*?</h1>', '', html, flags=re.S)

        # NEW: normalize any remaining relative asset links in the final HTML
        html = rewrite_paths_for_lecture(html)

        with open(dst_html, 'w', encoding='utf-8') as f:
            f.write(html)

        apply_site_theme(dst_html, root='../../', copy_assets=False)

        written.append(L)

    # Each lecture page's problems, as progress-tracker IDs in page order, so
    # the homepage can show progress on the "Find Problems by Lecture" buttons.
    import json
    lecture_totals = {str(L): [problem_src(item['path']) for item in problems_by_lec[L]]
                      for L in sorted(problems_by_lec)}
    assets_dir = os.path.join(DST_FOLDER, 'assets')
    os.makedirs(assets_dir, exist_ok=True)
    with open(os.path.join(assets_dir, 'lecture-totals.json'), 'w', encoding='utf-8') as f:
        json.dump(lecture_totals, f, sort_keys=True)

    return written

def build_lecture_links_block(lec_numbers):
    """Return a centered, no-scroll grid of lecture links with tidy spacing."""
    if not lec_numbers:
        return ""

    html = []
    # NOTE: no leading '---' (which pandoc turns into an <hr />)
    html.append("\n### 🔎 Find Problems by Lecture\n")
    html.append("<p>Jump to a page that collects all questions tagged for a given lecture.</p>\n")
    html.append('<p>🆕 <strong>New: sort problems by difficulty.</strong> Each lecture page can now sort its problems from easiest to hardest, or from newest to oldest. Start with the easy ones, then work up to exam-level problems.</p>\n')

    # A single centered grid: no flex shrink, fills up to 1100px, wraps nicely.
    html.append(
        '<div style="max-width:1100px;width:100%;margin:0 auto 24px;'
        'display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));'
        'gap:14px;">'
    )
    for L in sorted(lec_numbers):
        # Show the lecture's topics (from LECTURE_TOPICS) under its number, if it has any.
        topic = LECTURE_TOPICS.get(L, "").rstrip(".")
        topic_html = (
            f'<span style="display:block;font-size:.8em;color:#5c636a;white-space:normal;text-wrap:balance;'
            f'line-height:1.25;margin-top:.2rem;">{topic}</span>' if topic else ''
        )
        html.append(
            f'<a class="btn btn-light" '
            f'style="display:flex;flex-direction:column;justify-content:center;width:100%;'
            f'text-align:center;white-space:nowrap;padding:.55rem .8rem;" '
            f'href="lectures/lec{L}/index.html">Lecture {L}{topic_html}</a>'
        )
    html.append('</div>\n')

    return "".join(html)

# renders stars
AVG_REGEXP = r'<average>(\d+)<\/average>'
def stars_repl(matchobj, exam=False):
    avg_int = int(re.findall(AVG_REGEXP, matchobj[0])[0])
    stars = get_stars_from_average(avg_int)
    kind = 'exam' if exam else 'problem'
    return f'<hr><h5>Difficulty: {stars}</h5><p>The average score on this {kind} was {avg_int}%.'

# --- Front matter helpers (YAML at top of problem files) ---
FM_RE = re.compile(r'^---\s*\n(.*?)\n---\s*(.*)\Z', re.S)

def parse_frontmatter(s: str):
    """
    Returns (front: dict, body: str). If no front matter, returns ({}, s).
    """
    m = FM_RE.match(s)
    if not m:
        return {}, s
    data = yaml.safe_load(m.group(1)) or {}
    if not isinstance(data, dict):
        data = {}
    return data, m.group(2)

def process_problem(problem_str, problem_num, show_solution, lecture_html="", src=None):

    assert problem_str.count('# BEGIN PROB') == problem_str.count('# END PROB') == 1, 'Need exactly one # BEGIN PROB and # END PROB pair'

    problem_str = re.sub(AVG_REGEXP, stars_repl, problem_str)

    # Pandoc heading attributes: keep the usual id, and tag the heading with
    # the problem's source file for the progress tracker (see problem_src).
    attrs = f' {{#problem-{problem_num} data-src="{src}"}}' if src else ''

    if '# BEGIN SUBPROB' in problem_str:
        assert problem_str.count('# BEGIN SUBPROB') == problem_str.count('# END SUBPROB'), f'Different number of # BEGIN SUBPROB and # END SUBPROB in Problem {problem_num}'
        return process_problem_with_subparts(problem_str, problem_num, show_solution, lecture_html, attrs=attrs)

    else:
        return process_problem_no_subparts(problem_str, problem_num, show_solution, lecture_html=lecture_html, attrs=attrs)

# ---

def process_page(path, is_exam=True):
    '''Takes in a path to a YML file and returns a MD file with everything, along with the title of the page (which we access through params). Defaults to processing exams.'''
    r_file = open(path, 'r', encoding="UTF-8")
    r = r_file.read()
    r_file.close()
    params = yaml.safe_load(r)

    if 'show_solution' not in params.keys():
        params['show_solution'] = True
    
    out = read_html_config('include-head.html')
    # Every page gets the homepage's top menu bar; a page can turn it off with `nav: false`
    if params.get('nav', True):
        out += read_nav('../')
    out += create_top_info(params, is_exam=is_exam)

    # Quiz and exam pages get a timer at the real time limit, with solutions hidden until the student finishes
    kind = os.path.basename(os.path.dirname(path))
    if kind in ('quizzes', 'exams') and params['show_solution']:
        context = params.get('context') or ''
        hours = re.search(r'(\d+(?:\.\d+)?)\s*hours?\b', context)
        minutes = re.search(r'(\d+)\s*minutes', context)
        if hours:
            limit = round(float(hours.group(1)) * 60)
        elif minutes:
            limit = int(minutes.group(1))
        else:
            # A few pages don't say; use the usual length for that kind of test
            limit = 20 if kind == 'quizzes' else 180 if 'final' in path else 50
        out += read_html_config('include-timer.html').replace('{minutes}', str(limit)).replace('{kind}', 'quiz' if kind == 'quizzes' else 'exam')

    # Add information for the entire exam
    if 'data_info' in params.keys():
        info_path = os.path.join('problems', f'{params["data_info"]}.md')
        info_file = open(info_path, 'r', encoding='UTF-8')
        info = info_file.read()
        info_file.close()

        out += info + '\n\n --- \n\n'

    out += stitch(params['problems'], params['show_solution'])

    out += '$$ $$' # to enable latex always

    if 'footer' in params.keys():
        out += f'\n\n {params["footer"]} \n\n'

    # Temporary summer add-on to collect feedback
    out += '''
---

#### 👋 Feedback: Find an error? Still confused? Have a suggestion? <a href="https://forms.gle/WZ71FchnXU1K154d7">Let us know here</u></a>.

---
    
'''

    if 'title' in params.keys():
        title = params['title']
    else:
        title = None

    return out, title

def apply_site_theme(path, root='../', copy_assets=True):
    """Add shared appearance controls to generated pages, without changing authored content."""
    with open(path, encoding='utf-8') as rendered:
        html = rendered.read()
    header = read_html_config('include-theme.html').replace('{root}', root)
    controls = read_html_config('include-theme-controls.html')
    html = html.replace('</head>', header + '</head>', 1)
    # Keep the existing title/navigation order. Pages without a nav still get the switch.
    if '</nav>' in html:
        html = html.replace('</nav>', '</nav>' + controls, 1)
    else:
        html = html.replace('<body>', '<body>' + controls, 1)
    with open(path, 'w', encoding='utf-8') as rendered:
        rendered.write(html)
    if copy_assets:
        os.makedirs(os.path.join(DST_FOLDER, 'assets'), exist_ok=True)
        for asset in ('site-theme.css', 'site-theme.js'):
            shutil.copyfile(os.path.join('assets', asset), os.path.join(DST_FOLDER, 'assets', asset))


def write_page(path, called_from_write_all_pages=False):
    '''Takes in a path to a YML file and writes the MD file, runs pandoc, deletes the MD file'''

    sep = '/' if '/' in path else '\\'
    assignment_name = path.split(sep)[-1].replace('.yml', '')

    # is_discussion = 'disc' in path
    is_exam = 'midterm' in path or 'final' in path

    # Generate the Markdown
    page, title = process_page(path, is_exam=is_exam)

    # Write the Markdown
    open_path = os.path.join(DST_FOLDER, f'{assignment_name}.md')
    f = open(open_path, 'w', encoding='UTF-8') # CHANGED
    f.write(page)
    f.close()

    # Convert to HTML
    dst_folder_path = os.path.join(DST_FOLDER, assignment_name)

    if not os.path.exists(dst_folder_path):
        os.mkdir(dst_folder_path) # make folder

    # If an assignment title wasn't defined in params, try and create it using the file name
    # For discussions at least, we will specify it and process_page will return it
    if not title:
        title = format_assignment_name(assignment_name)
    src_path = os.path.join(DST_FOLDER, f'{assignment_name}.md')
    dst_path = os.path.join(DST_FOLDER, assignment_name, 'index.html')
    css_path = '../assets/theme.css'  # a URL, so always forward slashes (os.path.join gives \ on Windows)
    run_pandoc([*PANDOC_PAGE_ARGS, '-c', css_path, '--metadata', f'title={title}', *tab_title(title), src_path, '-o', dst_path], source=f'the {assignment_name} page')
    apply_site_theme(dst_path, copy_assets=not called_from_write_all_pages)

    # Delete the intermediate Markdown
    os.remove(src_path)

    # Copy over the images for just that page, but only if called individually
    if not called_from_write_all_pages:
        image_folders = [assignment_name]
        # Quiz pages (e.g. sp26-quiz3) keep their images in a per-term folder (sp26-quizzes)
        quiz_match = re.match(r'(\w+)-quiz\d+$', assignment_name)
        if quiz_match:
            image_folders.append(f'{quiz_match.group(1)}-quizzes')
        for folder in image_folders:
            src_path = os.path.join('assets', 'images', folder)
            dst_path = os.path.join(DST_FOLDER, src_path)
            if os.path.exists(src_path):
                if os.path.exists(dst_path):
                    shutil.rmtree(dst_path)
                shutil.copytree(src_path, dst_path)

        # Copy over exam PDFs; only adds/overwrites, never deletes
        if os.path.exists('pdfs'):
            shutil.copytree('pdfs', os.path.join(DST_FOLDER, 'pdfs'), dirs_exist_ok=True)

        # Keep the homepage progress totals in sync with the pages/ ymls
        refresh_exam_totals()

def update_page(path):
    '''Doesn't work for discussion files, yet.'''
    sep = '/' if '/' in path else '\\'
    assignment_name = path.split(sep)[-1].replace('.yml', '')
    is_exam = 'midterm' in path or 'final' in path

    # Generate the Markdown
    page, title = process_page(path, is_exam=is_exam)

    # Write the Markdown
    open_path = os.path.join(DST_FOLDER, f'{assignment_name}.md')
    f = open(open_path, 'w', encoding='UTF-8')
    f.write(page)
    f.close()

    dst_folder_path = os.path.join(DST_FOLDER, assignment_name)
    if not os.path.exists(dst_folder_path):
        os.mkdir(dst_folder_path) # make folder

    if not title:
        title = format_assignment_name(assignment_name)
    src_path = os.path.join(DST_FOLDER, f'{assignment_name}.md')
    tmp_path = os.path.join(DST_FOLDER, assignment_name, 'temp.html')
    dst_path = os.path.join(DST_FOLDER, assignment_name, 'index.html')
    css_path = '../assets/theme.css'  # a URL, so always forward slashes (os.path.join gives \ on Windows)
    run_pandoc([*PANDOC_PAGE_ARGS, '-c', css_path, '--metadata', f'title={title}', *tab_title(title), src_path, '-o', tmp_path], source=f'the {assignment_name} page')
    apply_site_theme(tmp_path)

    # Delete the intermediate Markdown
    os.remove(src_path)
    if os.path.exists(dst_path):
        os.remove(dst_path)
    os.rename(tmp_path, dst_path)

    refresh_exam_totals()


def write_exam_totals(assets_dir):
    '''Emit docs/assets/exam-totals.json:
        { "<slug>": { "total": N, "title": "..." }, ... }
    for every page in pages/exams/ and pages/quizzes/. Used by the home
    dashboard to compute accurate completion percentages and show real names.'''
    import json
    totals = {}
    yml_paths = glob.glob(os.path.join('pages', 'exams', '*.yml')) + \
                glob.glob(os.path.join('pages', 'quizzes', '*.yml'))
    for p in yml_paths:
        slug = os.path.splitext(os.path.basename(p))[0]
        try:
            with open(p, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
            probs = (data or {}).get('problems') or []
            title = (data or {}).get('title') or ''
            # In page order, so problems[N-1] is "Problem N" on that page.
            srcs = [problem_src(_problem_path_from_page_entry(p)) for p in probs]
            totals[slug] = { 'total': len(probs), 'title': title, 'problems': srcs }
        except Exception:
            # Don't let a bad YAML break the whole build.
            continue
    with open(os.path.join(assets_dir, 'exam-totals.json'), 'w',
              encoding='utf-8') as f:
        json.dump(totals, f, sort_keys=True)


def refresh_exam_totals():
    '''Rewrite exam-totals.json after a single-page build or a listen update,
    so the homepage totals don't go stale until the next full build.'''
    assets_dir = os.path.join(DST_FOLDER, 'assets')
    if os.path.isdir(assets_dir):
        write_exam_totals(assets_dir)


def write_all_pages(dir='pages'):
    '''Assumes all pages are specified in YML'''

    if os.path.exists(DST_FOLDER):
        delete_folder(DST_FOLDER)
    os.mkdir(DST_FOLDER)

    cname_path = os.path.join(DST_FOLDER, 'CNAME')
    cname = open(cname_path, 'w')
    cname.write('practice.dsc10.com')
    cname.close()

    shutil.copy(os.path.join('assets', 'favicon.ico'), DST_FOLDER)

    page_paths = os.path.join(dir, '*', '*.yml')
    all_paths = glob.glob(page_paths)
    for path in all_paths:
        write_page(path, called_from_write_all_pages=True)

    dst_path = os.path.join(DST_FOLDER, 'assets')
    shutil.copytree('assets', dst_path)

    write_exam_totals(dst_path)

    if os.path.exists('pdfs'):
        shutil.copytree('pdfs', os.path.join(DST_FOLDER, 'pdfs'))

    write_lecture_pages()


def create_index():
    # Read the authored homepage markdown
    with open('index.md', 'r', encoding='utf-8') as f_index:
        index_src = f_index.read()

    # Build <head> (bootstrap, theme, etc.) and the top menu bar
    out = read_html_config('include-head.html')
    out += read_nav()

    # Build the lecture links HTML
    lec_map = collect_problems_by_lecture()
    lec_numbers = sorted(lec_map.keys())
    lecture_block = build_lecture_links_block(lec_numbers)

    # Insert the lecture block *before* the feedback section if present.
    # This matches the "move feedback below the lecture grid" requirement.
    feedback_re = re.compile(
        r'(?s)\n+---\s*\n\s*####\s*.*?Let us know here.*?\n\s*---\s*\n'
    )
    m = feedback_re.search(index_src)
    if m:
        index_src_reordered = index_src[:m.start()] + lecture_block + index_src[m.start():]
    else:
        # Fallback: append at end if feedback block isn't found
        index_src_reordered = index_src + lecture_block

    out += '\n' + index_src_reordered

    # Write intermediate MD then render to HTML (unchanged)
    src_path = os.path.join(DST_FOLDER, 'index.md')
    with open(src_path, 'w', encoding='utf-8') as f:
        f.write(out)

    css_path = 'assets/theme.css'  # a URL, so always forward slashes (os.path.join gives \ on Windows)
    dst_path = os.path.join(DST_FOLDER, 'index.html')
    run_pandoc(['-c', css_path, '-s', src_path, '-o', dst_path], source='index.md')
    apply_site_theme(dst_path, root='')
    os.remove(src_path)

    # Strip Pandoc's auto H1 title (unchanged)
    with open(dst_path, 'r', encoding='utf-8') as f:
        html = f.read()
    html = re.sub(r'<h1 class="title">.*?</h1>', '', html, flags=re.S)
    with open(dst_path, 'w', encoding='utf-8') as f:
        f.write(html)



def _listen_paths(params):
    '''The problem files (and data_info file) a page is built from, for listen mode to watch.
       A problem entry can be "a, b", which is two files.'''
    names = [name for entry in params.get('problems') or [] for name in entry.split(', ')]
    if 'data_info' in params:
        names.append(params['data_info'])
    return [os.path.join('problems', f'{name}.md') for name in names]

def main():
    # No arguments: run all
    if len(sys.argv) == 1:
        write_all_pages()
        create_index()

    elif sys.argv[1] == 'index':
        create_index()

    elif sys.argv[1] == "listen":
            # Obtain the file paths for all markdown files.
            # We will be looking to see if the modification time changes to signal an update
            page_paths = os.path.join('pages', '*', '*.yml')
            all_paths = glob.glob(page_paths)
            
            # This creates an array that contains an entry for each yml file containing all the yml and md paths related to it.
            # These are all the files we would want to check for edits.
            listen_files = []
            for path in all_paths:
                r_file = open(path, 'r', encoding='UTF-8')
                r = r_file.read()
                r_file.close()
                params = yaml.safe_load(r)
                listen_files += [[path] + _listen_paths(params)]

            # This uses the same format as the listen_files variable to store the timestamp info for each file.
            # Timestamps are used to check for file changes to signal updates.
            cached_stamp = []
            for i,section in enumerate(listen_files):
                cached_stamp += [[]]
                for file in section:
                    cached_stamp[i] += [os.stat(file).st_mtime]


            # Beginning of listening loop.
            while True:
                try:
                    # Every second
                    time.sleep(1)
                    # For each markdown file
                    for i, section in enumerate(listen_files):
                        for j, path in enumerate(section):
                            # Get the last modified time stamp
                            stamp = os.stat(path).st_mtime
                            # Compare to currently cached timestamp
                            if stamp != cached_stamp[i][j]:
                                # When a yml file is updated, update tracked problems
                                if ".yml" in path:
                                    print(f"Updating tracked problems for {section[0]}")
                                    r_file = open(path, 'r', encoding='UTF-8')
                                    r = r_file.read()
                                    r_file.close()
                                    listen_files[i] = [path] + _listen_paths(yaml.safe_load(r))
                                    cached_stamp[i] = [os.stat(file).st_mtime for file in listen_files[i]]
                                # Update cached timestamp
                                cached_stamp[i][j] = stamp
                                print(f"Updating: {section[0]}")
                                # Update the HTML
                                update_page(section[0])
                                print("Finished Updating! Refresh the .html file on your browser to see changes!")
                                break
                except KeyboardInterrupt:
                    break
    else:
        for page in sys.argv[1:]:
            write_page(page)


def run_build():
    """Check the setup, then build, turning failures into clear messages and a non-zero exit."""
    # Checked first because a full build deletes docs/ before rebuilding it.
    try:
        check_pandoc_version()
    except PandocError as err:
        sys.exit(f"Build failed: {err}")

    full_build = len(sys.argv) == 1
    hint = "\ndocs/ may be incomplete. To get it back, run: git restore docs" if full_build else ""
    try:
        main()
    except (PandocError, ProblemError, FileNotFoundError) as err:
        sys.exit(f"Build failed: {err}{hint}")
    except Exception:
        print(f"Build failed unexpectedly.{hint}", file=sys.stderr)
        raise


if __name__ == '__main__':
    run_build()
