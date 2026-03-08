import RoomConfirmationTable from "@/components/RoomConfirmationTable";

export default function RoomsPage({ params }: { params: { id: string } }) {
  return (
    <div className="max-w-6xl mx-auto py-8">
      <RoomConfirmationTable projectId={params.id} />
    </div>
  );
}
