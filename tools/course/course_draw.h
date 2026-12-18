/* A course written by course.py, loaded and drawn. Include it in one file of the mod's, after course.py's header (COURSE_MODEL).

   courseLoad() at a run's start (gameState0, before init_CarMain: the game frees every texture when the city loads), courseDraw() in
   PutCourse in place of the city's pieces, after the sky. The city's textures are freed for it: nothing of the city is to be drawn. courseFree() gives
   the course's back during a run. */
#ifndef COURSE_DRAW_H
#define COURSE_DRAW_H

#define COURSE_MAGIC    0x45535243                      /* "CRSE" */
#define COURSE_RANGE    3000.0f                         /* tiles further than this from the camera are not drawn */
#define COURSE_EYE      ((float *)0x0C179840)           /* the camera's place */
#define COURSE_SLOTS    (*(unsigned char **)0x0C2AEC84) /* the texture slots: 8 bytes each, a use count first (nlInitCommonTexture) */
#define COURSE_SHIFT    (*(int *)0x0C2B3184)            /* nlSetCommonTextureOffset's: a number's slot is the number plus this */
#define COURSE_TILE(o, k) ((unsigned int *)((unsigned char *)(o) + (o)[2]) + 4 * (k))

int nlObjPutLoadTexture(void *model, void *table);
void gdc_CourseTexFree(void);
int gdc_CourseTexFreeOnce(int number);
void nlPushMatrix(int n);
void nlPopMatrix(int n);
int nlSetScaleFactor(float scale);
void nlObjPutUseViewMatrix(void *model);
int nlObjPutUseViewMatrixTrnsl(int model, float alpha);
int nlObjPutMvSetClosingMode(int mode);

static int courseLoadShift;                             /* COURSE_SHIFT as it was when the textures were loaded: freeing takes the same */

/* The first number from which n slots in a row are free, from the table's end down to slot 2500: the city's are from slot 2000 up, and a
   mod's among them comes out red, the game's dummy texture. -1: no such run. */
static int courseSlots(int n)
{
    unsigned char *slots = COURSE_SLOTS;
    int number, k;

    if (!slots)
        return -1;
    for (number = 2990 - n - COURSE_SHIFT; number > 2500 - COURSE_SHIFT; number--) {
        for (k = 0; k < n; k++)
            if (*(int *)(slots + 8 * (number + k + COURSE_SHIFT)))
                break;
        if (k == n)
            return number;
    }
    return -1;
}

/* The textures into a free run of slots, every record's number moved there (a record: its texture's number at +0x20, the length of its
   strips at +0x4C, the strips at +0x50; a 0 word ends the model). The shift is put back as it was: the game's text finds its texture
   through it. 0: no course in memory, or no room. */
static int courseLoad(void)
{
    unsigned int *o = (unsigned int *)COURSE_MODEL;
    unsigned char *p;
    int shift = COURSE_SHIFT, first, k;

    if (o[0] != COURSE_MAGIC)
        return 0;
    gdc_CourseTexFree();
    courseLoadShift = COURSE_SHIFT;
    first = courseSlots((int)o[1]);
    if (first >= 0) {
        for (k = 0; k < (int)o[5]; k++) {
            p = (unsigned char *)o + COURSE_TILE(o, k)[0] + 24;
            while (*(int *)p < 0) {
                *(int *)(p + 0x20) += first - (int)o[4];
                p += 0x50 + *(unsigned int *)(p + 0x4C);
            }
            nlObjPutLoadTexture((unsigned char *)o + COURSE_TILE(o, k)[0], (unsigned char *)o + o[3] - 16 * first);   /* the table by number */
        }
        o[4] = first;
    }
    COURSE_SHIFT = shift;
    return first >= 0;
}

static void courseFree(void)
{
    unsigned int *o = (unsigned int *)COURSE_MODEL;
    int shift = COURSE_SHIFT, k;

    COURSE_SHIFT = courseLoadShift;
    for (k = 0; k < (int)o[1]; k++)
        gdc_CourseTexFreeOnce((int)o[4] + k);
    COURSE_SHIFT = shift;
}

/* The tiles near the camera, in the world's own coordinates; the see-through ones, from o[6] on, last and through the translucent call. The
   scale factor is left at 2, as the city's drawing leaves it. */
static void courseDraw(void)
{
    unsigned int *o = (unsigned int *)COURSE_MODEL, *t;
    float dx, dz;
    int k;

    if (o[0] != COURSE_MAGIC)
        return;
    for (k = 0; k < (int)o[5]; k++) {
        t = COURSE_TILE(o, k);
        dx = *(float *)&t[1] - COURSE_EYE[0];
        dz = *(float *)&t[2] - COURSE_EYE[2];
        if (dx * dx + dz * dz > COURSE_RANGE * COURSE_RANGE)
            continue;
        nlPushMatrix(0);
        if (k < (int)o[6])
            nlObjPutUseViewMatrix((unsigned char *)o + t[0]);
        else {
            nlSetScaleFactor(1.0f);
            nlObjPutUseViewMatrixTrnsl((int)((unsigned char *)o + t[0]), 1.0f);
            nlSetScaleFactor(2.0f);
        }
        nlPopMatrix(1);
    }
    if (o[6] < o[5])
        nlObjPutMvSetClosingMode(-1);                   /* what the shadows drawn after it expect */
}

#endif
