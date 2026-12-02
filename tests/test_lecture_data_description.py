"""Lecture questions reuse their canonical page's shared data description."""
import shutil

from bs4 import BeautifulSoup

from conftest import GOOD_PROBLEM, REPO, page_yml


def build(site):
    result = site.run()
    assert result.returncode == 0, result.stdout + result.stderr
    return BeautifulSoup((site.root / 'docs/lectures/lec1/index.html').read_text(), 'lxml')


def test_shared_description_renders_inside_each_question_and_updates(site):
    site.write('problems/fa99-midterm/q02.md', GOOD_PROBLEM.replace('What is', 'Second question: what is'))
    site.write('pages/exams/fa99-midterm.yml', page_yml(['fa99-midterm/q01', 'fa99-midterm/q02']) + 'data_info: fa99-midterm/data-info\n')
    info = site.write('problems/fa99-midterm/data-info.md', '''Shared **dataset** with $x^2$.

| Location | Temp |
| --- | --- |
| Coast | 90 |

![Data](../assets/images/fa99-midterm/pic.png)

```py
values = [1, 2]
```
''')
    soup = build(site)
    panels = soup.select('.lec-problem > details.lec-data-description')
    assert len(panels) == 2
    for panel in panels:
        assert not panel.has_attr('open')
        assert panel.summary.get_text() == 'View data description'
        assert panel.select_one('strong').get_text() == 'dataset'
        assert 'Coast' in panel.table.get_text()
        assert panel.select_one('.math')
        assert 'values' in panel.pre.get_text()
        assert panel.img['src'] == '../../assets/images/fa99-midterm/pic.png'
        assert (site.root / 'docs/lectures/lec1' / panel.img['src']).exists()
        assert panel.find_next_sibling('h2')['data-src'].startswith('fa99-midterm/q0')
    ids = [el['id'] for panel in panels for el in panel.select('[id]')]
    assert len(ids) == len(set(ids))
    info.write_text(info.read_text().replace('Shared', 'UPDATED-SHARED'))
    soup = build(site)
    assert len(soup.select('.lec-data-description')) == 2
    assert all('UPDATED-SHARED' in p.get_text() for p in soup.select('.lec-data-description'))
    assert 'UPDATED-SHARED' in (site.root / 'docs/fa99-midterm/index.html').read_text()


def test_no_description_and_hidden_source_do_not_add_panels(site):
    assert not build(site).select('.lec-data-description')
    site.write('problems/missing-hidden-description.md', 'HIDDEN-DESCRIPTION')
    site.write('pages/exams/fa98-midterm.yml', page_yml(['fa99-midterm/q01'], show_solution=False) + 'data_info: missing-hidden-description\n')
    assert not build(site).select('.lec-data-description')


def test_canonical_source_supplies_description_not_reusing_discussion(site):
    site.write('problems/fa99-midterm/data-info.md', 'CANONICAL-DATA')
    page = site.root / 'pages/exams/fa99-midterm.yml'
    page.write_text(page.read_text() + 'data_info: fa99-midterm/data-info\n')
    site.write('problems/disc01/data-info.md', 'DISCUSSION-DATA')
    site.write('pages/disc/disc01.yml', page_yml(['fa99-midterm/q01']) + 'data_info: disc01/data-info\n')
    soup = build(site)
    assert len(soup.select('.lec-data-description')) == 1
    assert 'CANONICAL-DATA' in soup.select_one('.lec-data-description').get_text()
    assert 'DISCUSSION-DATA' not in soup.get_text()


def test_real_fall_26_quiz_2_oct3_is_available_on_lecture_pages(site):
    for folder in ('problems/fa26-quizzes/quiz2', 'assets/images/fa26-quizzes'):
        shutil.copytree(REPO / folder, site.root / folder)
    target = site.root / 'pages/quizzes/fa26-quiz2.yml'
    target.parent.mkdir(parents=True)
    shutil.copy(REPO / 'pages/quizzes/fa26-quiz2.yml', target)
    result = site.run()
    assert result.returncode == 0, result.stdout + result.stderr
    found = 0
    for page in (site.root / 'docs/lectures').rglob('index.html'):
        soup = BeautifulSoup(page.read_text(), 'lxml')
        for question in soup.select('.lec-problem'):
            if not question.select_one('a[href*="fa26-quiz2/index.html"]'):
                continue
            panel = question.select_one('details.lec-data-description')
            assert panel and not panel.has_attr('open')
            assert 'oct3' in panel.get_text()
            image = panel.select_one('img[src$="quiz2_df.png"]')
            assert image['src'] == '../../assets/images/fa26-quizzes/quiz2_df.png'
            assert (page.parent / image['src']).is_file()
            found += 1
    assert found >= 3


def test_existing_pages_and_lecture_questions_match_baseline(site):
    """Only the new disclosure may change; original quiz/exam/home output stays identical."""
    import subprocess
    site.write('problems/fa99-midterm/data-info.md', 'Context with a **table**.\n\n| A | B |\n| --- | --- |\n| 1 | 2 |\n')
    page = site.root / 'pages/exams/fa99-midterm.yml'
    page.write_text(page.read_text() + 'data_info: fa99-midterm/data-info\n')
    import sys
    # Compare against rendering with lecture context omitted, without depending
    # on Git HEAD (which changes when this feature is committed or merged).
    result = subprocess.run([sys.executable, '-c', """import run
collect = run.collect_problems_by_lecture
def without_descriptions():
    return {n: [{k: v for k, v in item.items() if k != 'data_info'}
                for item in items] for n, items in collect().items()}
run.collect_problems_by_lecture = without_descriptions
run.run_build()
"""], cwd=site.root, capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr
    before = BeautifulSoup((site.root / 'docs/lectures/lec1/index.html').read_text(), 'lxml')
    unchanged_paths = ['docs/fa99-midterm/index.html', 'docs/index.html',
                       'docs/assets/exam-totals.json', 'docs/assets/lecture-totals.json']
    outputs = {p: (site.root / p).read_bytes() for p in unchanged_paths}
    after = build(site)
    assert after.select_one('.lec-data-description')
    for panel in after.select('.lec-data-description'):
        panel.decompose()
    # Compare question text, solution markup, progress identities, and navigation.
    for selector in ['.lec-problem', '.accordion', 'script', 'nav']:
        normalize = lambda el: ' '.join(str(el).split())
        assert [normalize(x) for x in before.select(selector)] == [normalize(x) for x in after.select(selector)]
    for p, old in outputs.items():
        assert (site.root / p).read_bytes() == old, p


def test_data_description_keeps_single_page_and_listen_workflow(site):
    import subprocess
    import sys
    site.write('problems/fa99-midterm/data-info.md', 'ORIGINAL-CONTEXT')
    page = site.root / 'pages/exams/fa99-midterm.yml'
    page.write_text(page.read_text() + 'data_info: fa99-midterm/data-info\n')
    assert site.run('pages/exams/fa99-midterm.yml').returncode == 0
    site.write('problems/fa99-midterm/data-info.md', 'UPDATED-CONTEXT')
    result = subprocess.run([sys.executable, '-c', '''import run, yaml
params = yaml.safe_load(open('pages/exams/fa99-midterm.yml'))
assert 'problems/fa99-midterm/data-info.md' in run._listen_paths(params)
run.update_page('pages/exams/fa99-midterm.yml')
'''], cwd=site.root, capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr
    exam = (site.root / 'docs/fa99-midterm/index.html').read_text()
    assert 'UPDATED-CONTEXT' in exam and 'ORIGINAL-CONTEXT' not in exam
    assert 'lec-data-description' not in exam
    assert 'UPDATED-CONTEXT' in build(site).select_one('.lec-data-description').get_text()


def test_video_preambles_removed_only_from_lecture_descriptions(site):
    # Real fixtures cover both Markdown link lists and HTML walkthrough links.
    sources = [p for p in (REPO / 'problems').rglob('data-info.md')
               if p.read_text().startswith('#### Video 🎥')]
    assert sources
    import run
    for source in sources:
        original = source.read_text()
        expected = original.split('\n---\n', 1)[1].lstrip()
        assert run.strip_lecture_video_intro(original) == expected, source
    for unchanged in ('Video streaming services are popular.',
                      '#### Video 🎥\n\nNo separator: preserve this.',
                      'Dataset first.\n\n#### Video 🎥\nLink\n---\nMore data'):
        assert run.strip_lecture_video_intro(unchanged) == unchanged

    source = REPO / 'problems/fa25-final/data-info.md'
    original = source.read_text()
    info = site.write('problems/fa99-midterm/data-info.md', original)
    page = site.root / 'pages/exams/fa99-midterm.yml'
    page.write_text(page.read_text() + 'data_info: fa99-midterm/data-info\n')
    panel = build(site).select_one('.lec-data-description')
    assert 'Winter is coming' in panel.get_text()
    assert 'snow' in panel.get_text()
    assert not panel.select('a[href*="podcast.ucsd.edu"]')
    assert 'walkthrough' not in panel.get_text()
    assert panel.img['src'] == '../../assets/images/fa25-final/data-info.jpg'
    exam = BeautifulSoup((site.root / 'docs/fa99-midterm/index.html').read_text(), 'lxml')
    assert len(exam.select('a[href*="podcast.ucsd.edu"]')) == 5
    assert 'Winter is coming' in exam.get_text()
    assert info.read_text() == original
