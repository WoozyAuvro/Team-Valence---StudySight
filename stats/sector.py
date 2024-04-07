class Sector:
    def __init__(self, date_time, exam_serial, exam_marks, subject, sub_subject, table_data, edu_level, isBook, book_name):
        self.date_time = date_time
        self.exam_serial = exam_serial
        self.exam_marks = exam_marks
        self.subject = subject
        self.sub_subject = sub_subject
        self.table_data = table_data
        self.edu_level = edu_level
        self.isBook = isBook
        self.book_name = book_name

    class TableData:
        def __init__(self, question, score, conclusion, details, question_topic, images):
            self.question = question
            self.score = score
            self.conclusion = conclusion
            self.details = details
            self.question_topic = question_topic
            self.images = images
