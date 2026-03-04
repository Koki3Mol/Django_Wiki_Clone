import markdown2

def markdown_to_html(markdown_text):
    return markdown2.markdown(markdown_text, safe_mode='escape')


