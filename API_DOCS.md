# API Documentation

## Endpoints

### Auth

#### `POST /auth/signup`

Signup


#### `POST /auth/register`

Register


#### `POST /auth/login`

Login


#### `GET /auth/me`

Me


### List Item

#### `GET /lists`

Get Lists


#### `GET /lists/{list_id}`

Get List By Id


#### `POST /lists`

Create List


#### `PUT /lists/{list_id}`

Update List


#### `DELETE /lists/{list_id}`

Delete List


#### `POST /teams/{team_id}/lists`

Create List For Team


### Membership

#### `GET /memberships`

List Memberships


#### `GET /memberships/{membership_id}`

Get Membership


#### `POST /memberships`

Create Membership


#### `PUT /memberships/{membership_id}`

Update Membership


#### `DELETE /memberships/{membership_id}`

Delete Membership


#### `PUT /teams/{team_id}/members/{user_id}`

Change Member Role


### Seed

#### `POST /seed`

Seed Database


### Stats

#### `GET /stats/summary`

Get Stats Summary


### Task

#### `GET /tasks`

List Tasks


#### `GET /tasks/{task_id}`

Get Task


#### `POST /tasks`

Create Task


#### `PUT /tasks/{task_id}`

Update Task


#### `DELETE /tasks/{task_id}`

Delete Task


### Team

#### `GET /`

List Teams


#### `GET /{team_id}`

Get Team


#### `POST /`

Create Team


#### `PUT /{team_id}`

Update Team


#### `DELETE /{team_id}`

Delete Team


### User

#### `GET /users`

List Users


#### `GET /users/{user_id}`

Get User


#### `POST /users`

Create User


#### `PUT /users/{user_id}`

Update User

