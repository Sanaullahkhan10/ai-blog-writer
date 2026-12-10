# embed_images.py - outputs/images/ ki maujooda images blog mein jodta hai
from blog_agent.artifacts import reembed

found, total = reembed()
print("Embedded", found, "of", total, "images -> outputs/latest_blog.md")
