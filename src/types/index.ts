export interface ITeacher {
  id: string;
  name: string;
  email: string;
  avatar: string;
  bio: string;
  subjects: string[];
  hourlyRate: number;
  rating: number;
  reviewCount: number;
  experience: number;
  education: string;
  languages: string[];
  availability: IAvailability[];
  location: string;
  isOnline: boolean;
}

export interface IAvailability {
  day: string;
  startTime: string;
  endTime: string;
}

export interface IReview {
  id: string;
  teacherId: string;
  studentId: string;
  studentName: string;
  rating: number;
  comment: string;
  createdAt: string;
}

export interface IStudent {
  id: string;
  name: string;
  email: string;
  avatar: string;
  subjects: string[];
  level: string;
}

export interface IBooking {
  id: string;
  teacherId: string;
  studentId: string;
  subject: string;
  date: string;
  startTime: string;
  endTime: string;
  status: 'pending' | 'confirmed' | 'cancelled' | 'completed';
  notes?: string;
}

export interface ISubject {
  id: string;
  name: string;
  category: string;
  icon: string;
}
