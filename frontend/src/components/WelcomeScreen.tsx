// WelcomeScreen component

interface WelcomeScreenProps {
  onSuggestedQuestion: (question: string) => void;
}

export const WelcomeScreen: React.FC<WelcomeScreenProps> = ({ onSuggestedQuestion }) => {
  const suggestedQuestions = [
    { title: 'Admissions', emoji: '📝' },
    { title: 'Notices', emoji: '📢' },
    { title: 'Examination', emoji: '📋' },
    { title: 'Placements', emoji: '💼' },
    { title: 'Academic Calendar', emoji: '📅' },
    { title: 'Departments', emoji: '🏫' },
    { title: 'Scholarships', emoji: '🎓' },
    { title: 'Hostels', emoji: '🏠' },
  ];

  return (
    <div className="flex flex-col items-center justify-center min-h-screen px-4 py-8 bg-gradient-to-b from-white to-slate-100">
      <div className="text-center mb-12">
        <div className="mb-6">
          <div className="w-20 h-20 mx-auto bg-red-900 rounded-full flex items-center justify-center">
            <span className="text-3xl text-white font-bold">N</span>
          </div>
        </div>
        <h1 className="text-5xl font-bold text-red-900 mb-2">NSUT AI Assistant</h1>
        <p className="text-gray-600 text-lg max-w-xl">
          Ask questions about admissions, academics, notices, departments, placements, examinations, campus facilities, and university information.
        </p>
      </div>

      <div className="w-full max-w-4xl">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {suggestedQuestions.map((item, index) => (
            <button
              key={index}
              onClick={() => onSuggestedQuestion(item.title)}
              className="p-4 bg-white border-2 border-slate-200 rounded-lg hover:border-red-900 hover:shadow-lg transition-all duration-200 text-center group"
            >
              <div className="text-3xl mb-2">{item.emoji}</div>
              <div className="text-gray-900 font-semibold group-hover:text-red-900 transition-colors">
                {item.title}
              </div>
            </button>
          ))}
        </div>
      </div>

      <div className="mt-12 text-center">
        <p className="text-gray-500 text-sm">
          Powered by NSUT Knowledge Base • Secure & Private
        </p>
      </div>
    </div>
  );
};
