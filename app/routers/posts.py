from .. import models, schemas, oauth2
from fastapi import FastAPI, Response, status, HTTPException, Depends, APIRouter
from typing import List, Optional
from sqlalchemy.orm import Session
from ..database import get_db
from sqlalchemy import func
# from .. import 

router = APIRouter(
    prefix="/posts",
    tags=['Posts']
)


@router.get("/", response_model=List[schemas.PostOut])
def get_posts(db: Session = Depends(get_db), current_user: int = Depends(oauth2.get_current_user), limit: int = 10, skip: int = 0, search: Optional[str] = ""): #we don't wanna skip any posts by default, that's why skip = 0
    # cursor.execute("""SELECT * FROM posts""")
    # posts = cursor.fetchall()

    # .filter(models.Posts.owner_id == current_user.id)
    # print(search)

    # posts = db.query(models.Posts).filter(models.Posts.title.contains(search)).limit(limit).offset(skip).all()

    posts = db.query(models.Posts, func.count(models.Vote.post_id).label("votes")).join(models.Vote, models.Vote.post_id == models.Posts.id, isouter=True).group_by(models.Posts.id).filter(models.Posts.title.contains(search)).limit(limit).offset(skip).all()

    return posts


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schemas.Post)
def create_post(post: schemas.PostCreate, db: Session = Depends(get_db), current_user: models.User = Depends(oauth2.get_current_user)):
    #print(post.dict()) converts the pydantic model to a dictionary
    #post_dict = post.dict() creating a dictionary to store the post that was sent(converting to py dico before storing)
    #post_dict['id'] = randrange(0, 10000) assigning a random number to the id key in the dictionary (ranging from 0 - 10000). id is important cos of easy unique identification and retrieval
    #my_posts.append(post_dict) appending the post to the in-memory list of posts

    #cursor.execute("""INSERT INTO posts (title, content, published) VALUES (%s, %s, %s) RETURNING * """,(post.title, post.content, post.published)) we do it this way - sanitizing the input data in order to prevent SQL Injection

    #new_post = cursor.fetchone() using a new variable: 'new_post' to store the new post (anytime we create a new post, it must be returned); .fetchone() will help us return the new post

    #conn.commit() we have to do this so that the data can actually be saved in the DB. If you don't do this, the API testing will appear fine, but it won't be saved in the DB.
    # new_post = models.Posts(title = post.title, content = post.content, published = post.published) inefficient for when we have many fields
    # print(current_user.id)
    new_post = models.Posts(owner_id=current_user.id, **post.dict())
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return new_post


@router.get("/{id}", response_model=schemas.PostOut)
def get_post(id: int, db: Session = Depends(get_db), current_user: int = Depends(oauth2.get_current_user)):
    # cursor.execute("""SELECT * FROM posts WHERE id = %s """, (str(id))) 
    # post = cursor.fetchone()
    # post = db.query(models.Posts).filter(models.Posts.id == id).first()

    post = db.query(models.Posts, func.count(models.Vote.post_id).label("votes")).join(models.Vote, models.Vote.post_id == models.Posts.id, isouter=True).group_by(models.Posts.id).filter(models.Posts.id == id).first()

    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Post with id: {id} was not found")
    
    # if post.owner_id != current_user.id:
    #     raise HTTPException(status_code=
    #                         status.HTTP_403_FORBIDDEN, detail="Not authorized to perform requested actiion")

    return post
    


""" DELETING A POST """

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_posts(id: int, db: Session = Depends(get_db), current_user: int = Depends(oauth2.get_current_user)):
    # cursor.execute("""DELETE FROM posts where id = %s RETURNING *""", (str(id),))
    # deleted_post = cursor.fetchone() 
    # conn.commit()

    post_query = db.query(models.Posts).filter(models.Posts.id == id) #create a query to get a post with a certain id without running it

    post = post_query.first()
    
    if post == None: #if it doesn't exist, handle it
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"post with id {id} does not exist")
    
    if post.owner_id != current_user.id:
        raise HTTPException(status_code=
                            status.HTTP_403_FORBIDDEN, detail="Not authorized to perform requested actiion")
    
    post_query.delete(synchronize_session=False) #if it exists, delete the post frm the DB and don’t bother updating the session’s in-memory state.
    db.commit() #since, we're making changes to the DB, commit the change
   
    return Response(status_code=status.HTTP_204_NO_CONTENT)
    


@router.put("/{id}", response_model=schemas.Post)
def update_posts(id: int, updated_post: schemas.PostCreate, db: Session = Depends(get_db), current_user: int = Depends(oauth2.get_current_user)): #we use our schema to ensure the post is in the correct form that we want it.
    # cursor.execute("""UPDATE posts SET title = %s, content = %s, published = %s WHERE id = %s RETURNING *""", (post.title, post.content, post.published, str(id)))
    # updated_post = cursor.fetchone()
    # conn.commit()
    
    post_query = db.query(models.Posts).filter(models.Posts.id == id)

    post = post_query.first()
    
    if post == None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"post with id {id} does not exist")

    if post.owner_id != current_user.id:
        raise HTTPException(status_code=
                            status.HTTP_403_FORBIDDEN, detail="Not authorized to perform requested actiion")
    
    post_query.update(updated_post.dict(), synchronize_session=False)
    db.commit()
    
    return post_query.first()
