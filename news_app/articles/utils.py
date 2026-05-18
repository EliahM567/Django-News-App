import tweepy
from django.conf import settings


def post_to_x(article):
    try:
        auth = tweepy.OAuth1UserHandler(
            settings.X_API_KEY,
            settings.X_API_SECRET,
            settings.X_ACCESS_TOKEN,
            settings.X_ACCESS_SECRET
        )

        api = tweepy.API(auth)

        message = f"{article.title}\n\n{article.content[:200]}..."

        api.update_status(message)

    except Exception as e:
        print("X post failed:", e)