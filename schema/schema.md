# NST PlacePrep — Complete MongoDB Schema Design
> **For the scraping team.** This document covers all 13 collections in the database.

---

## Database Overview

| Collection Name | Model | Purpose |
|---|---|---|
| `users` | User | Auth identity for every person |
| `student_profiles` | StudentProfile | Extended student data (1:1 with User) |
| `faculty_profiles` | FacultyProfile | Extended faculty data (1:1 with User) |
| `faculty_invites` | FacultyInvite | Admin-initiated faculty invitations |
| `companies` | Company | ⭐ **Scraper Target** — Company intelligence |
| `questions` | Question | ⭐ **Scraper Target** — Interview questions |
| `interview_experiences` | InterviewExperience | ⭐ **Scraper Target** — Student experiences |
| `doubt_threads` | DoubtThread | Student–faculty Q&A threads |
| `session_bookings` | SessionBooking | 1:1 mentorship session bookings |
| `notifications` | Notification | In-app notification feed |
| `question_completions` | QuestionCompletion | Tracks which questions a student solved |
| `user_roadmaps` | UserRoadmap | Student's week-by-week prep plan per company |
| `messages` | Message | Direct messages between student and faculty |

---

## ⭐ 1. `companies` Collection
> **Primary scraping target.** Populate this first — all other scraped data references it.

```js
{
  _id: ObjectId,
  slug: String,           // REQUIRED, UNIQUE — lowercase, e.g. "google", "microsoft"
  name: String,           // REQUIRED, UNIQUE — e.g. "Google"
  category: String,       // REQUIRED — enum: "maang" | "product" | "service" | "startup" | "bfsi" | "other"
  tier: String,           // optional — e.g. "Tier 1"
  country: String,        // default: "India"
  logoUrl: String,        // URL to logo image
  hiringStatus: String,   // enum: "Active Hiring" | "Slow Hiring" | "Paused" — default: "Active Hiring"
  avgSalaryLpa: String,   // e.g. "12-18 LPA"
  avgProcessWeeks: String,// e.g. "3-4 weeks"
  hiringNote: String,     // e.g. "Hiring for SDE roles only"
  successRate: String,    // e.g. "32%"

  roundStructure: [       // interview round breakdown
    {
      roundNumber: Number,   // REQUIRED — 1, 2, 3...
      roundName: String,     // REQUIRED — e.g. "Online Assessment"
      roundType: String,     // REQUIRED — enum: "Coding" | "System Design" | "HR" | "Aptitude" | "LLD" | "Domain" | "Managerial"
      typicalDurationMin: Number, // optional — e.g. 90
      description: String,   // optional
    }
  ],

  topicFrequency: [       // which topics come up most in interviews
    {
      topicSlug: String,     // REQUIRED — e.g. "dynamic-programming"
      topicName: String,     // REQUIRED — e.g. "Dynamic Programming"
      frequencyPct: Number,  // REQUIRED — 0 to 100
      questionCount: Number, // default: 0
    }
  ],

  difficultyDistribution: {
    Easy: Number,    // default: 33
    Medium: Number,  // default: 47
    Hard: Number,    // default: 20
  },

  lastSyncedAt: Date,     // ⬅ UPDATE THIS every time scraper runs
  isSeeded: Boolean,      // default: false — set true for scraped/seeded data
  createdAt: Date,        // auto
}
```

**Indexes:** `slug` (unique), `name` (unique), `category`, `{ name: "text" }`, `{ category, hiringStatus }`

---

## ⭐ 2. `questions` Collection
> **Primary scraping target.** Must resolve `companyId` + `companySlug` from `companies` first.

```js
{
  _id: ObjectId,
  companyId: ObjectId,     // REQUIRED — ref: companies._id
  companySlug: String,     // REQUIRED — denormalized, e.g. "google"
  companyName: String,     // REQUIRED — denormalized, e.g. "Google"
  roundType: String,       // REQUIRED — enum: "Coding" | "System Design" | "HR" | "Aptitude" | "LLD" | "Domain" | "Managerial"
  roundNumber: Number,     // optional — which round this appeared in
  problemSummary: String,  // REQUIRED — e.g. "Find the longest palindromic substring"
  difficulty: String,      // REQUIRED — enum: "Easy" | "Medium" | "Hard"
  topics: [String],        // e.g. ["Dynamic Programming", "String"]
  source: String,          // REQUIRED — e.g. "leetcode" | "gfg" | "glassdoor" | "nst_internal"
  sourceUrl: String,       // original URL where question was found
  leetcodeUrl: String,     // direct Leetcode problem link if available
  frequencyScore: Number,  // 0 to 1 — how often asked (default: 0)
  xpValue: Number,         // default: 10
  isHot: Boolean,          // default: false — mark trending questions
  verified: Boolean,       // default: false — admin reviews before publishing
  isSeeded: Boolean,       // default: false
  createdAt: Date,         // auto
}
```

**Indexes:** `companyId`, `companySlug`, `roundType`, `difficulty`, `topics`, `{ companyId, roundType, difficulty }`, `{ problemSummary: "text" }`, `{ frequencyScore: -1 }`

---

## ⭐ 3. `interview_experiences` Collection
> **Secondary scraping target.** Pull from Leetcode Discuss, GFG, Glassdoor.

```js
{
  _id: ObjectId,
  studentId: ObjectId,     // REQUIRED — ref: users._id (use a bot/scraper user account's ID)
  studentName: String,     // REQUIRED — denormalized (use "Anonymous" or author name)
  companyId: ObjectId,     // REQUIRED — ref: companies._id
  companySlug: String,     // REQUIRED — denormalized
  companyName: String,     // REQUIRED — denormalized
  role: String,            // REQUIRED — e.g. "SDE-1", "Data Analyst"
  interviewDate: Date,     // REQUIRED — when the interview happened
  outcome: String,         // REQUIRED — enum: "offer" | "rejected" | "waiting"
  overallDifficulty: String,// REQUIRED — enum: "Easy" | "Medium" | "Hard"
  roundsCount: Number,     // REQUIRED — total rounds (min: 1)

  rounds: [                // one entry per interview round
    {
      roundNumber: Number,    // REQUIRED
      type: String,           // e.g. "Coding", "HR"
      topics: [String],       // e.g. ["Arrays", "Trees"]
      description: String,    // REQUIRED — what happened in this round
      cleared: Boolean,       // REQUIRED — did they pass this round?
    }
  ],

  experienceText: String,  // REQUIRED — full experience narrative (min 50 chars)
  tips: String,            // optional — tips for future candidates

  upvoteCount: Number,     // default: 0
  upvotedBy: [ObjectId],   // array of users who upvoted
  isVerified: Boolean,     // default: false — KEEP FALSE for scraped data until admin reviews
  source: String,          // REQUIRED — e.g. "leetcode" | "gfg" | "glassdoor" | "nst_internal"
  isSeeded: Boolean,       // default: false
  createdAt: Date,         // auto
}
```

**Indexes:** `studentId`, `companyId`, `companySlug`, `isVerified`, `{ companySlug, isVerified, createdAt: -1 }`, `{ upvoteCount: -1 }`

---

## 4. `users` Collection
> **Not a scraping target.** Used internally for auth. The scraper needs a bot user.

```js
{
  _id: ObjectId,
  email: String,          // REQUIRED, UNIQUE — e.g. "scraper-bot@nst.edu"
  passwordHash: String,   // REQUIRED — bcrypt hash (never returned in queries)
  role: String,           // enum: "student" | "faculty" | "admin"
  isActive: Boolean,      // default: true
  lastLoginAt: Date,
  lastSeenAt: Date,
  isSeeded: Boolean,
  createdAt: Date,
  updatedAt: Date,
}
```

---

## 5. `student_profiles` Collection
> **Not a scraping target.** Managed by students during onboarding.

```js
{
  _id: ObjectId,
  userId: ObjectId,           // REQUIRED, UNIQUE — ref: users._id
  fullName: String,           // REQUIRED
  batch: String,              // REQUIRED — e.g. "2025"
  branch: String,             // REQUIRED — e.g. "CSE"
  year: String,               // enum: "1st" | "2nd" | "3rd" | "4th"
  avatarUrl: String,
  onboardingComplete: Boolean,// default: false
  placementStatus: String,    // enum: "PLACED" | "IN_PROGRESS" | "INACTIVE" — default: "IN_PROGRESS"
  placedCompany: String,      // if placed
  placedRole: String,         // if placed
  bio: String,
  phone: String,
  linkedinUrl: String,
  githubUrl: String,
  xpTotal: Number,            // default: 0
  currentStreakDays: Number,  // default: 0
  lastActiveAt: Date,
  targetDomains: [String],    // onboarding selection
  targetCategories: [String], // onboarding selection — e.g. ["maang", "product"]
  topicSelfRatings: Map<String, Number>, // topic → self-rating 1-5
  targetCompanySlugs: [String],
  prepWeeksCommitted: Number, // default: 12
  onboardingCompletedAt: Date,
  isSeeded: Boolean,
  createdAt: Date,
  updatedAt: Date,
}
```

---

## 6. `faculty_profiles` Collection
> **Not a scraping target.**

```js
{
  _id: ObjectId,
  userId: ObjectId,        // REQUIRED, UNIQUE — ref: users._id
  fullName: String,        // REQUIRED
  initials: String,        // REQUIRED — max 3 chars, e.g. "PN"
  subject: String,         // REQUIRED — e.g. "Data Structures"
  stream: String,
  avatarUrl: String,
  status: String,          // enum: "ACTIVE" | "INACTIVE" | "PENDING" | "INVITE_PENDING" — default: "PENDING"
  acceptCount: Number,     // session accepts
  declineCount: Number,    // session declines
  satisfactionAvg: Number, // 0-5
  responseRate: Number,    // 0-100
  lastActiveAt: Date,
  employeeId: String,
  department: String,
  joinedDate: String,
  expertises: [String],    // e.g. ["DSA", "System Design"]
  title: String,           // e.g. "Assistant Professor"
  experience: String,      // e.g. "5 years"
  campus: String,
  isSeeded: Boolean,
  createdAt: Date,
  updatedAt: Date,
}
```

---

## 7. `doubt_threads` Collection
> **Not a scraping target.** Managed by students/faculty in-app.

```js
{
  _id: ObjectId,
  studentId: ObjectId,            // REQUIRED — ref: users._id
  studentName: String,            // REQUIRED — denormalized
  assignedFacultyId: ObjectId,    // optional — ref: users._id
  assignedFacultyName: String,    // optional — denormalized
  subject: String,                // REQUIRED — max 200 chars
  body: String,                   // REQUIRED
  tag: String,                    // REQUIRED — enum: "DSA" | "System Design" | "LLD" | "HR" | "General" | "Web Development" | "Aptitude"
  status: String,                 // enum: "pending" | "answered" | "resolved" — default: "pending"
  replies: [
    {
      _id: ObjectId,
      authorId: ObjectId,         // ref: users._id
      authorName: String,
      authorRole: String,         // "student" | "faculty"
      body: String,
      sentAt: Date,
    }
  ],
  isSeeded: Boolean,
  resolvedAt: Date,
  createdAt: Date,
}
```

---

## 8. `session_bookings` Collection
> **Not a scraping target.** Created by students booking sessions.

```js
{
  _id: ObjectId,
  studentId: ObjectId,     // REQUIRED — ref: users._id
  studentName: String,     // REQUIRED — denormalized
  facultyId: ObjectId,     // REQUIRED — ref: users._id
  facultyName: String,     // REQUIRED — denormalized
  topic: String,           // REQUIRED — max 300 chars
  notes: String,
  requestedDate: String,   // REQUIRED — "YYYY-MM-DD"
  requestedTime: String,   // REQUIRED — "HH:mm"
  durationMin: Number,     // REQUIRED — enum: 30 | 60
  status: String,          // enum: "pending" | "confirmed" | "proposed" | "completed" | "cancelled" — default: "pending"
  meetLink: String,        // Jitsi URL — auto-generated on confirm
  proposedDate: String,    // "YYYY-MM-DD" — if faculty proposes alternative
  proposedTime: String,    // "HH:mm"
  studentFeedbackRating: Number, // 1-5
  isSeeded: Boolean,
  createdAt: Date,
  updatedAt: Date,
}
```

---

## 9. `notifications` Collection
> **Not a scraping target.** Auto-created by backend services.

```js
{
  _id: ObjectId,
  userId: ObjectId,   // REQUIRED — ref: users._id (who receives the notification)
  type: String,       // enum: "badge" | "new_company" | "roadmap" | "experience" | "question" | "xp" | "session" | "doubt" | "system"
  title: String,      // REQUIRED
  subtitle: String,
  iconName: String,   // Lucide icon name
  isRead: Boolean,    // default: false
  isSeeded: Boolean,
  createdAt: Date,
}
```

---

## 10. `question_completions` Collection
> **Not a scraping target.** Tracks student progress.

```js
{
  _id: ObjectId,
  studentId: ObjectId,  // REQUIRED — ref: users._id
  questionId: ObjectId, // REQUIRED — ref: questions._id
  roadmapId: ObjectId,  // optional — ref: user_roadmaps._id
  companySlug: String,  // REQUIRED — denormalized
  difficulty: String,   // REQUIRED — "Easy" | "Medium" | "Hard"
  xpEarned: Number,     // REQUIRED
  isSeeded: Boolean,
  completedAt: Date,    // default: now
}
```
**Unique constraint:** `{ studentId, questionId }` — prevents double XP

---

## 11. `user_roadmaps` Collection
> **Not a scraping target.** Auto-generated from student onboarding selections.

```js
{
  _id: ObjectId,
  studentId: ObjectId,     // REQUIRED — ref: users._id
  companyId: ObjectId,     // REQUIRED — ref: companies._id
  companySlug: String,     // REQUIRED — denormalized
  companyName: String,     // REQUIRED — denormalized
  companyLogoUrl: String,
  roleName: String,        // REQUIRED — e.g. "SDE-1"
  weeksCommitted: Number,  // REQUIRED — 1-52
  currentWeek: Number,     // default: 1
  pctComplete: Number,     // 0-100
  isActive: Boolean,       // default: true
  weeks: [
    {
      weekNumber: Number,
      topicLabel: String,
      totalQuestions: Number,
      doneQuestions: Number,
      status: String,      // "done" | "active" | "locked"
    }
  ],
  isSeeded: Boolean,
  addedAt: Date,
}
```
**Unique constraint:** `{ studentId, companyId, roleName }`

---

## 12. `messages` Collection
> **Not a scraping target.** Student ↔ Faculty direct messages.

```js
{
  _id: ObjectId,
  conversationId: String,  // REQUIRED — format: "<studentId>_<facultyId>"
  senderId: ObjectId,      // REQUIRED — ref: users._id
  senderRole: String,      // "student" | "faculty"
  body: String,            // REQUIRED — max 4000 chars
  seen: Boolean,           // default: false
  createdAt: Date,
  updatedAt: Date,
}
```

---

## 13. `faculty_invites` Collection
> **Not a scraping target.** Admin flow only.

```js
{
  _id: ObjectId,
  email: String,               // REQUIRED, UNIQUE
  fullName: String,            // REQUIRED
  stream: String,
  invitedByAdminId: ObjectId,  // REQUIRED — ref: users._id
  token: String,               // REQUIRED, UNIQUE — UUID v4
  tokenExpiresAt: Date,        // 7 days from creation
  acceptedAt: Date,
  isSeeded: Boolean,
  createdAt: Date,
}
```

---

## Scraping Team: Key Rules

### ✅ Collections YOU will write to:
1. **`companies`** — Core company data
2. **`questions`** — Interview questions
3. **`interview_experiences`** — Interview stories

### ❌ Collections you must NOT write to:
All others — these are managed by the app itself.

### Critical rules:
1. **Always set `isSeeded: false`, `verified: false`, `isVerified: false`** for scraped data — admin reviews before it goes live.
2. **Always denormalize correctly** — when inserting a `Question`, include both `companyId` (ObjectId) AND `companySlug` (String) AND `companyName` (String). Same for `interview_experiences`.
3. **Look up the `Company` first** — do a `db.companies.findOne({ slug: "google" })` to get the `_id` before inserting questions.
4. **Update `lastSyncedAt`** on the Company document every time you scrape it.
5. **Use `source`** field to track where data came from — e.g. `"leetcode"`, `"gfg"`, `"glassdoor"`.
6. **Never use the app's `MONGODB_URI`** — create your own Atlas cluster and use the same schema design.

### Recommended insertion order:
```
1. companies (must exist first)
        ↓
2. questions  (references companies._id + companySlug)
        ↓
3. interview_experiences  (references companies._id + companySlug)
```