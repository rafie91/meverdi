"""Share previews retain each page's localized title, description and canonical URL."""
from html import escape
from django.conf import settings
from .editorial_photos import EDITORIAL_PHOTOS

DEFAULT_IMAGE = 'editorial-photo-shell-versus-kernel.webp'
def social_values(page, heading, desc, *, path=None):
    from .build import stories
    story = stories.get(page.strip('/').split('/')[-1]) if page.startswith(('/articles/','/news/')) else None
    if story and story.get('photo') in EDITORIAL_PHOTOS:
        photo=EDITORIAL_PHOTOS[story['photo']]
        filename, width, height=photo['file'],photo['width'],photo['height']
    else:
        filename, width, height=DEFAULT_IMAGE,900,586
    return {'title':heading+' | MEVERDI','description':desc,'url':settings.SITE_URL.rstrip('/')+(path or page),
            'image':settings.SITE_URL.rstrip('/')+'/assets/'+filename,'width':width,'height':height,
            'type':'article' if story else 'website'}

def social_markup(page, heading, desc, *, path=None):
    v=social_values(page,heading,desc,path=path)
    vals={'og:type':v['type'],'og:title':v['title'],'og:description':v['description'],'og:url':v['url'],
          'og:image':v['image'],'og:image:width':v['width'],'og:image:height':v['height'],'og:image:type':'image/webp',
          'og:image:alt':v['title']}
    result=''.join(f'<meta property="{k}" content="{escape(str(x),quote=True)}">' for k,x in vals.items())
    vals={'twitter:card':'summary_large_image','twitter:title':v['title'],'twitter:description':v['description'],'twitter:image':v['image']}
    return result+''.join(f'<meta name="{k}" content="{escape(str(x),quote=True)}">' for k,x in vals.items())

def edition_social(page,path,translations=None):
    from .build import index
    translations=translations or {}
    heading,_,_,_,desc=next(row for row in index if row[1]==page)
    return social_markup(page, translations.get(heading,heading),translations.get(desc,desc),path=path)
