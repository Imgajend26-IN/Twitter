from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login, logout
from django.contrib.auth.models import User

from .models import Tweet, Like, Comment
from .forms import TweetForm


# ======================
# SIGNUP
# ======================
def signup_view(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('tweet_list')
    else:
        form = UserCreationForm()

    return render(request, 'registration/signup.html', {'form': form})


# ======================
# LOGIN
# ======================
def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect('tweet_list')
    else:
        form = AuthenticationForm()

    return render(request, 'registration/login.html', {'form': form})


# ======================
# LOGOUT
# ======================
def logout_view(request):
    logout(request)
    return redirect('tweet_list')


# ======================
# PROFILE PAGE
# ======================
def profile_view(request, username):
    from django.contrib.auth.models import User
    user = get_object_or_404(User, username=username)
    tweets = Tweet.objects.filter(user=user).order_by('-created_at')

    return render(request, 'tweet/profile.html', {
        'profile_user': user,
        'tweets': tweets
    })

# ======================
# TWEET LIST
# ======================
def tweet_list(request):
    tweets = Tweet.objects.all().order_by('-created_at')

    for tweet in tweets:
        tweet.liked_by_user = False
        if request.user.is_authenticated:
            tweet.liked_by_user = tweet.likes.filter(
                user=request.user
            ).exists()

    return render(request, 'tweet/tweet_list.html', {'tweets': tweets})


# ======================
# CREATE TWEET
# ======================
@login_required
def tweet_create(request):
    if request.method == "POST":
        form = TweetForm(request.POST, request.FILES)
        if form.is_valid():
            tweet = form.save(commit=False)
            tweet.user = request.user
            tweet.save()
            return redirect('tweet_list')
    else:
        form = TweetForm()

    return render(request, 'tweet/tweet_form.html', {'form': form})


# ======================
# LIKE TOGGLE (AJAX)
# ======================
@login_required
def like_tweet(request, tweet_id):
    tweet = get_object_or_404(Tweet, id=tweet_id)

    like, created = Like.objects.get_or_create(
        user=request.user,
        tweet=tweet
    )

    liked = True

    if not created:
        like.delete()
        liked = False

    return JsonResponse({
        "liked": liked,
        "total_likes": tweet.likes.count()
    })


# ======================
# ADD COMMENT
# ======================
@login_required
def add_comment(request, tweet_id):
    tweet = get_object_or_404(Tweet, id=tweet_id)

    if request.method == "POST":
        text = request.POST.get("comment")

        if text:
            Comment.objects.create(
                user=request.user,
                tweet=tweet,
                text=text
            )

    return redirect('tweet_list')


# ======================
# DELETE COMMENT
# ======================
@login_required
def delete_comment(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)

    if comment.user == request.user:
        comment.delete()

    return redirect('tweet_list')



# ======================
# EDIT TWEET (OWNER ONLY)
# ======================
@login_required
def tweet_edit(request, tweet_id):
    tweet = get_object_or_404(Tweet, id=tweet_id, user=request.user)

    if request.method == "POST":
        form = TweetForm(request.POST, request.FILES, instance=tweet)
        if form.is_valid():
            form.save()
            return redirect('tweet_list')
    else:
        form = TweetForm(instance=tweet)

    return render(request, 'tweet/tweet_form.html', {'form': form})


# ======================
# DELETE TWEET (OWNER ONLY)
# ======================
@login_required
def tweet_delete(request, tweet_id):
    tweet = get_object_or_404(Tweet, id=tweet_id, user=request.user)

    if request.method == "POST":
        tweet.delete()
        return redirect('tweet_list')

    return render(request, 'tweet/tweet_confirm_delete.html', {'tweet': tweet})

def profile_view(request, username):
    user = get_object_or_404(User, username=username)
    tweets = Tweet.objects.filter(user=user).order_by('-created_at')

    total_tweets = tweets.count()
    total_likes = sum(tweet.likes.count() for tweet in tweets)

    context = {
        "profile_user": user,
        "tweets": tweets,
        "total_tweets": total_tweets,
        "total_likes": total_likes
    }

    return render(request, "profile.html", context)